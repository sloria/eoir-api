from __future__ import annotations

import datetime as dt

import pytest
from acis_browser import CaptchaError, CaseNotFoundError, UpstreamError

from eoir_api.settings import RateLimit
from eoir_api.usage import REJECTED

from .conftest import BODY, METERED, NOW, OWNER, lookup, lookup_rows, seed

pytestmark = pytest.mark.anyio


def epoch(ts: dt.datetime) -> str:
    return str(int(ts.timestamp()))


##### Quota #####


async def test_lookup_under_quota_succeeds(client, usage_service):
    await seed(usage_service, *(dt.timedelta(hours=h) for h in (20, 10, 5, 1)))
    response = await lookup(client)
    assert response.status_code == 200
    assert response.headers["X-RateLimit-Limit"] == "5"
    assert response.headers["X-RateLimit-Remaining"] == "0"
    assert response.headers["X-RateLimit-Reset"] == epoch(NOW + dt.timedelta(hours=4))


async def test_lookup_at_quota_returns_429_until_oldest_ages_out(
    client, usage_service, browser
):
    await seed(usage_service, *(dt.timedelta(hours=h) for h in (23, 10, 5, 2, 1)))
    response = await lookup(client)
    assert response.status_code == 429
    assert response.json()["detail"] == "Daily quota exceeded"
    assert response.json()["code"] == "quota_exceeded"
    assert response.headers["Retry-After"] == "3600"
    assert response.headers["X-RateLimit-Limit"] == "5"
    assert response.headers["X-RateLimit-Remaining"] == "0"
    assert response.headers["X-RateLimit-Reset"] == epoch(NOW + dt.timedelta(hours=1))
    assert browser.calls == []
    assert (await lookup_rows(usage_service))[-1].outcome == "quota_exceeded"


async def test_rejected_lookups_do_not_delay_quota_reset(
    client, usage_service, time_machine
):
    await seed(usage_service, *(dt.timedelta(hours=h) for h in (23, 10, 5, 2, 1)))
    for _ in range(3):
        assert (await lookup(client)).status_code == 429
    response = await lookup(client)
    assert response.headers["X-RateLimit-Reset"] == epoch(NOW + dt.timedelta(hours=1))
    time_machine.move_to(NOW + dt.timedelta(hours=1, seconds=1), tick=False)
    response = await lookup(client)
    assert response.status_code == 200
    assert response.headers["X-RateLimit-Remaining"] == "0"


async def test_rows_older_than_24h_do_not_count(client, usage_service):
    await seed(usage_service, *[dt.timedelta(hours=25)] * 5)
    response = await lookup(client)
    assert response.status_code == 200
    assert response.headers["X-RateLimit-Remaining"] == "4"


async def test_cache_hits_do_not_count(client):
    for _ in range(6):
        response = await lookup(client)
        assert response.status_code == 200
    assert response.json()["cached"] is True
    assert response.headers["X-RateLimit-Remaining"] == "4"


async def test_cache_hit_is_served_when_over_quota(client, usage_service):
    assert (await lookup(client)).status_code == 200
    await seed(usage_service, *[dt.timedelta(hours=1)] * 4)
    response = await lookup(client)
    assert response.status_code == 200
    assert response.json()["cached"] is True


async def test_captcha_failure_does_not_count(client, usage_service, browser):
    browser.error = CaptchaError("rejected", reason=CaptchaError.Reason.REJECTED)
    response = await lookup(client)
    assert response.status_code == 503
    assert response.headers["X-RateLimit-Remaining"] == "5"
    assert response.headers["X-RateLimit-Reset"] == epoch(NOW)
    assert [r.outcome for r in await lookup_rows(usage_service)] == ["captcha"]


async def test_upstream_error_does_not_count(client, usage_service, browser):
    browser.error = UpstreamError("ACIS returned HTTP 500")
    response = await lookup(client)
    assert response.status_code == 502
    assert response.headers["X-RateLimit-Remaining"] == "5"
    assert [r.outcome for r in await lookup_rows(usage_service)] == ["upstream_error"]


async def test_not_found_counts(client, browser):
    browser.error = CaseNotFoundError("No case info found")
    response = await lookup(client)
    assert response.status_code == 404
    assert response.headers["X-RateLimit-Remaining"] == "4"


async def test_tenant_without_quota_is_never_limited(client, usage_service):
    await seed(usage_service, *[dt.timedelta(hours=1)] * 10, tenant="owner")
    response = await lookup(client, headers=OWNER)
    assert response.status_code == 200
    assert not any(h.lower().startswith("x-ratelimit") for h in response.headers)


async def test_quota_is_per_tenant(client, usage_service):
    await seed(usage_service, *[dt.timedelta(hours=1)] * 5, tenant="owner")
    response = await lookup(client)
    assert response.status_code == 200
    assert response.headers["X-RateLimit-Remaining"] == "4"


##### Rate limit #####


def set_rate_limit(settings, tenant, *, limit, window=600):
    [config] = [t for t in settings.tenants if t.name == tenant]
    config.rate_limit = RateLimit(limit=limit, window=window)


def minutes(*values):
    return [dt.timedelta(minutes=m) for m in values]


def refresh(n):
    return {**BODY, "a_number": f"10000000{n}", "refresh": True}


async def test_lookup_at_rate_limit_returns_429_with_retry_after(
    client, settings, usage_service, browser
):
    set_rate_limit(settings, "owner", limit=3)
    await seed(usage_service, *minutes(9, 5, 1), tenant="owner")
    response = await lookup(client, headers=OWNER)
    assert response.status_code == 429
    assert response.json()["code"] == "rate_limited"
    assert response.json()["detail"] == "Rate limit exceeded. Retry later."
    # The oldest lookup, 9 minutes ago, leaves the 10-minute window in 60s
    assert response.headers["Retry-After"] == "60"
    assert browser.calls == []
    assert (await lookup_rows(usage_service))[-1].outcome == "rate_limited"


async def test_rate_limit_window_rolls_as_old_lookups_age_out(
    client, settings, usage_service, time_machine
):
    set_rate_limit(settings, "owner", limit=3)
    await seed(usage_service, *minutes(9, 5, 1), tenant="owner")
    time_machine.move_to(NOW + dt.timedelta(seconds=59), tick=False)
    response = await lookup(client, headers=OWNER)
    assert response.status_code == 429
    assert response.headers["Retry-After"] == "1"
    time_machine.move_to(NOW + dt.timedelta(seconds=60), tick=False)
    assert (await lookup(client, headers=OWNER)).status_code == 200


async def test_failed_attempts_count_toward_rate_limit_but_not_quota(
    client, settings, usage_service, browser
):
    set_rate_limit(settings, "metered", limit=2)
    browser.error = CaptchaError("rejected", reason=CaptchaError.Reason.NO_RESPONSE)
    assert (await lookup(client)).status_code == 503
    browser.error = UpstreamError("ACIS returned HTTP 500")
    assert (await lookup(client)).status_code == 502
    browser.error = None
    response = await lookup(client)
    assert response.status_code == 429
    assert response.json()["code"] == "rate_limited"
    assert response.headers["X-RateLimit-Remaining"] == "5"
    assert [r.outcome for r in await lookup_rows(usage_service)] == [
        "captcha",
        "upstream_error",
        "rate_limited",
    ]


async def test_cache_hits_and_rejections_do_not_count_toward_rate_limit(
    client, settings, usage_service
):
    set_rate_limit(settings, "owner", limit=2)
    for outcome in REJECTED:
        await seed(usage_service, *minutes(1, 1), tenant="owner", outcome=outcome)
    await seed(usage_service, *minutes(1, 1), tenant="owner", cached=True)
    for _ in range(3):
        assert (await lookup(client, headers=OWNER)).status_code == 200
    assert (await lookup(client, headers=OWNER)).json()["cached"] is True
    assert (await lookup(client, OWNER, refresh(1))).status_code == 200
    assert (await lookup(client, OWNER, refresh(2))).status_code == 429


async def test_quota_is_checked_before_rate_limit(client, settings, usage_service):
    set_rate_limit(settings, "metered", limit=5)
    await seed(usage_service, *minutes(5, 4, 3, 2, 1))
    response = await lookup(client)
    assert response.json()["code"] == "quota_exceeded"


async def test_rate_limit_counts_in_flight_lookups(client, settings, service):
    set_rate_limit(settings, "owner", limit=2)
    service._tenant_pending["owner"] = 2
    response = await lookup(client, headers=OWNER)
    assert response.status_code == 429
    assert response.json()["code"] == "rate_limited"
    # Nothing has finished yet, so a slot frees up a whole window from now
    assert response.headers["Retry-After"] == "600"


async def test_rate_limit_is_per_tenant(client, settings, usage_service):
    set_rate_limit(settings, "owner", limit=2)
    set_rate_limit(settings, "metered", limit=2)
    await seed(usage_service, *minutes(2, 1), tenant="owner")
    assert (await lookup(client, METERED, refresh(1))).status_code == 200
    assert (await lookup(client, OWNER, refresh(2))).status_code == 429


##### Recording #####


@pytest.mark.parametrize(
    ("error", "outcome"),
    [
        (None, "ok"),
        (CaseNotFoundError("No case info found"), "not_found"),
        (CaptchaError("boom", reason=CaptchaError.Reason.NO_REQUEST), "captcha"),
        (UpstreamError("ACIS returned HTTP 500"), "upstream_error"),
    ],
)
async def test_each_lookup_records_one_row(
    client, usage_service, browser, error, outcome
):
    browser.error = error
    await lookup(client)
    [row] = await lookup_rows(usage_service)
    assert row.tenant == "metered"
    assert row.outcome == outcome
    assert not row.cached
    assert row.ts == NOW
    assert row.duration_ms is not None


async def test_cache_hit_records_cached_row(client, usage_service):
    await lookup(client)
    await lookup(client)
    rows = await lookup_rows(usage_service)
    assert [(r.outcome, r.cached, r.duration_ms) for r in rows[1:]] == [("ok", 1, None)]


##### Prune #####


async def test_prune_deletes_rows_past_retention(usage_service):
    keep = dt.timedelta(days=usage_service.retention_days - 1)
    await seed(usage_service, keep + dt.timedelta(days=2), keep)
    deleted = await usage_service.prune()
    assert deleted == 1
    assert [r.ts for r in await lookup_rows(usage_service)] == [NOW - keep]
