from __future__ import annotations

import asyncio
import contextlib
import datetime as dt

import anyio
import anyio.lowlevel
import pytest
from acis_browser import CaptchaError
from acis_core.nationalities import resolve

from eoir_api.exceptions import (
    BrowserUnavailableError,
    QueueTimeoutError,
    RateLimitedError,
)
from eoir_api.service import CaseService
from eoir_api.settings import Browser, Proxy, RateLimit, Secret, Tenant
from eoir_api.usage import TenantUsage

from .conftest import FakeACISBrowser, lookup_rows

pytestmark = pytest.mark.anyio

A_NUMBER = "999999999"
VE = resolve("VE")


@pytest.fixture
def usage(usage_service) -> TenantUsage:
    return TenantUsage(
        usage_service, Tenant(name="owner", key=Secret("owner-test-secret"))
    )


##### Cache #####


async def test_second_call_is_served_from_cache(usage, service, browser):
    first = await service.get_case(A_NUMBER, VE, usage=usage)
    second = await service.get_case(A_NUMBER, VE, usage=usage)

    assert first.cached is False
    assert second.cached is True
    # The browser was only driven once.
    assert browser.calls == [(A_NUMBER, "VE", "VENEZUELA")]


async def test_cache_hit_does_not_refresh_retrieved_at(usage, service, time_machine):
    first = await service.get_case(A_NUMBER, VE, usage=usage)
    time_machine.move_to(dt.datetime(2026, 7, 25, 12, 30, tzinfo=dt.UTC), tick=False)
    second = await service.get_case(A_NUMBER, VE, usage=usage)

    assert second.retrieved_at == first.retrieved_at
    assert second.retrieved_at == dt.datetime(2026, 7, 25, 12, 0, tzinfo=dt.UTC)


async def test_cache_expires(usage, service, browser, time_machine, settings):
    await service.get_case(A_NUMBER, VE, usage=usage)
    time_machine.move_to(
        dt.datetime(2026, 7, 25, 12, 0, tzinfo=dt.UTC)
        + dt.timedelta(seconds=settings.lookup.cache_ttl + 1),
        tick=False,
    )
    result = await service.get_case(A_NUMBER, VE, usage=usage)

    assert result.cached is False
    assert len(browser.calls) == 2


async def test_refresh_bypasses_cache(usage, service, browser):
    await service.get_case(A_NUMBER, VE, usage=usage)
    result = await service.get_case(A_NUMBER, VE, usage=usage, refresh=True)

    assert result.cached is False
    assert len(browser.calls) == 2


async def test_cache_is_keyed_on_nationality(usage, service, browser):
    await service.get_case(A_NUMBER, VE, usage=usage)
    await service.get_case(A_NUMBER, resolve("MX"), usage=usage)
    assert browser.calls == [
        (A_NUMBER, "VE", "VENEZUELA"),
        (A_NUMBER, "MX", "MEXICO"),
    ]


async def test_failures_are_not_cached(usage, service, browser):
    browser.error = CaptchaError("boom", reason=CaptchaError.Reason.NO_RESPONSE)
    with pytest.raises(CaptchaError):
        await service.get_case(A_NUMBER, VE, usage=usage)

    browser.error = None
    result = await service.get_case(A_NUMBER, VE, usage=usage)
    assert result.cached is False
    assert len(browser.calls) == 2


async def test_lookup_is_cached_even_if_recording_fails(
    usage, service, browser, monkeypatch
):
    async def fail(**kwargs):
        raise RuntimeError("db down")

    with monkeypatch.context() as m:
        m.setattr(usage.service, "record", fail)
        with pytest.raises(RuntimeError):
            await service.get_case(A_NUMBER, VE, usage=usage)

    result = await service.get_case(A_NUMBER, VE, usage=usage)
    assert result.cached is True
    assert len(browser.calls) == 1


async def test_cancelled_lookup_is_not_recorded_as_ok(
    usage, service, browser, usage_service
):
    started, _ = hold_lookups(browser)
    task = asyncio.ensure_future(service.get_case(A_NUMBER, VE, usage=usage))
    await started.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task

    [row] = await lookup_rows(usage_service)
    assert row.outcome == "upstream_error"


##### Queue guard #####


async def test_queue_guard_rejects_when_wait_is_too_long(usage, service, browser):
    service.avg_lookup_seconds = 12.0
    # Simulate a deep queue
    service._pending = 20  # 20 * 12s = 240s > max_queue_wait (30s)

    with pytest.raises(QueueTimeoutError):
        await service.get_case(A_NUMBER, VE, usage=usage)
    assert browser.calls == []
    [row] = await lookup_rows(usage.service)
    assert row.outcome == "queue_full"


async def test_queue_guard_allows_a_short_queue(usage, service):
    service.avg_lookup_seconds = 12.0
    service._pending = 2  # 24s, well under the limit

    result = await service.get_case(A_NUMBER, VE, usage=usage)
    assert result.cached is False


async def test_cache_hits_skip_the_queue_guard(usage, service):
    await service.get_case(A_NUMBER, VE, usage=usage)

    service._pending = 100
    result = await service.get_case(A_NUMBER, VE, usage=usage)
    assert result.cached is True


async def test_pending_is_released_after_a_failure(usage, service, browser):
    browser.error = CaptchaError("boom", reason=CaptchaError.Reason.NO_RESPONSE)
    with pytest.raises(CaptchaError):
        await service.get_case(A_NUMBER, VE, usage=usage)
    assert service.pending == 0


##### Tenant max_concurrency #####


def hold_lookups(browser) -> tuple[anyio.Event, anyio.Event]:
    started, release = anyio.Event(), anyio.Event()
    lookup = browser.lookup

    async def held(*args):
        started.set()
        await release.wait()
        return await lookup(*args)

    browser.lookup = held  # type: ignore[method-assign]
    return started, release


@pytest.fixture
def maxed(usage_service) -> TenantUsage:
    return TenantUsage(
        usage_service,
        Tenant(name="capped", key=Secret("capped-test-secret"), max_concurrency=1),
    )


async def test_max_concurrency_is_released_after_a_lookup_fails(
    maxed, service, browser
):
    browser.error = CaptchaError("boom", reason=CaptchaError.Reason.NO_RESPONSE)
    with pytest.raises(CaptchaError):
        await service.get_case(A_NUMBER, VE, usage=maxed)

    browser.error = None
    result = await service.get_case(A_NUMBER, VE, usage=maxed)
    assert result.cached is False


async def test_cache_hit_is_served_to_a_tenant_at_max_concurrency(
    maxed, service, browser
):
    await service.get_case(A_NUMBER, VE, usage=maxed)
    started, release = hold_lookups(browser)

    async def in_flight() -> None:
        await service.get_case("100000001", VE, usage=maxed)

    async with anyio.create_task_group() as tg:
        tg.start_soon(in_flight)
        await started.wait()
        result = await service.get_case(A_NUMBER, VE, usage=maxed)
        release.set()

    assert result.cached is True


##### Tenant rate limit #####


def rate_limited(usage_service, limit: int) -> TenantUsage:
    tenant = Tenant(
        name="bursty",
        key=Secret("bursty-test-secret"),
        rate_limit=RateLimit(limit=limit, window=600),
    )
    return TenantUsage(usage_service, tenant)


async def test_concurrent_requests_admit_exactly_the_rate_limit(
    usage_service, service, browser, settings, monkeypatch
):
    limit, requests = 3, 12
    settings.lookup.max_queue_wait = 3600
    usage = rate_limited(usage_service, limit)
    _, release = hold_lookups(browser)
    decided = 0
    all_decided = anyio.Event()
    check_rate = service._check_rate

    async def counted_check_rate(usage: TenantUsage) -> None:
        nonlocal decided
        try:
            await check_rate(usage)
        finally:
            decided += 1
            if decided == requests:
                all_decided.set()

    monkeypatch.setattr(service, "_check_rate", counted_check_rate)

    async def request(n: int) -> None:
        with contextlib.suppress(RateLimitedError):
            await service.get_case(f"1000000{n:02}", VE, usage=usage)

    with anyio.fail_after(5):
        async with anyio.create_task_group() as tg:
            for n in range(requests):
                tg.start_soon(request, n)
            # Hold every admitted lookup in flight until all requests are decided
            await all_decided.wait()
            release.set()

    rows = await lookup_rows(usage_service)
    assert sorted(r.outcome for r in rows) == ["ok"] * limit + ["rate_limited"] * (
        requests - limit
    )


async def test_rate_limit_counts_a_lookup_until_it_is_recorded(
    usage_service, service, browser, monkeypatch
):
    usage = rate_limited(usage_service, limit=1)
    record = usage_service.record
    recording, release = anyio.Event(), anyio.Event()

    async def slow_record(**kwargs):
        recording.set()
        await release.wait()
        await record(**kwargs)

    monkeypatch.setattr(usage_service, "record", slow_record)

    async def first() -> None:
        await service.get_case(A_NUMBER, VE, usage=usage)

    async with anyio.create_task_group() as tg:
        tg.start_soon(first)
        await recording.wait()
        monkeypatch.setattr(usage_service, "record", record)
        with pytest.raises(RateLimitedError):
            await service.get_case("100000001", VE, usage=usage)
        release.set()


##### Browser dispatch #####


CAPTCHA = CaptchaError("boom", reason=CaptchaError.Reason.REJECTED)


@pytest.fixture
def browsers(master_hearing):
    return {
        "a": FakeACISBrowser(payload=master_hearing),
        "b": FakeACISBrowser(payload=master_hearing),
    }


@pytest.fixture
def multi_browser_service(browsers, settings, clock):
    return CaseService(browsers, settings, clock=clock)


async def test_lookups_alternate_between_idle_browsers(
    usage, multi_browser_service, browsers, clock
):
    a, b = browsers.values()
    for i in range(4):
        await multi_browser_service.get_case(f"10000000{i}", VE, usage=usage)
        clock.now += 15
    assert len(a.calls) == 2
    assert len(b.calls) == 2


async def test_captcha_retries_on_another_browser(
    usage, multi_browser_service, browsers
):
    a, b = browsers.values()
    a.error = CAPTCHA
    result = await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    assert result.cached is False
    assert len(a.calls) == 1
    assert len(b.calls) == 1

    await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert len(a.calls) == 1
    assert len(b.calls) == 2


async def test_browser_is_used_again_after_cooldown(
    usage, multi_browser_service, browsers, settings, clock
):
    a = browsers["a"]
    a.error = CAPTCHA
    await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    a.error = None

    clock.now += settings.lookup.captcha_cooldown + 1
    await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert len(a.calls) == 2


async def test_all_browsers_unavailable_raises_with_retry_after(
    usage, multi_browser_service, browsers
):
    a, b = browsers.values()
    a.error = b.error = CAPTCHA
    with pytest.raises(CaptchaError):
        await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    assert len(a.calls) == len(b.calls) == 1

    with pytest.raises(BrowserUnavailableError) as excinfo:
        await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert 0 < excinfo.value.retry_after <= 300
    assert len(a.calls) == len(b.calls) == 1
    rejected = (await lookup_rows(usage.service))[-1]
    assert rejected.outcome == "captcha"


@pytest.fixture
def sleeps(clock, monkeypatch) -> list[float]:
    sleeps: list[float] = []

    async def fake_sleep(delay: float) -> None:
        sleeps.append(delay)
        clock.now += delay

    monkeypatch.setattr("eoir_api.service.anyio.sleep", fake_sleep)
    return sleeps


async def test_lookup_interval_applies_per_browser(
    usage, browsers, settings, clock, sleeps
):
    settings.lookup.interval = 30
    service = CaseService(browsers, settings, clock=clock)

    await service.get_case("100000000", VE, usage=usage)
    clock.now += 10
    await service.get_case("100000001", VE, usage=usage)
    assert sleeps == []

    clock.now += 10
    await service.get_case("100000002", VE, usage=usage)
    assert sleeps == [10]


async def test_browser_interval_overrides_the_lookup_interval(
    usage, browsers, settings, clock, sleeps
):
    settings.lookup.interval = 30
    settings.browsers = [Browser(name="a", interval=10), Browser(name="b")]
    service = CaseService(browsers, settings, clock=clock)

    for i in range(4):
        await service.get_case(f"10000000{i}", VE, usage=usage)
    # a, b, then a twice, 10 s apart
    assert sleeps == [10, 10]


async def test_lookup_skips_a_browser_still_waiting_out_its_interval(
    usage, browsers, settings, clock, sleeps
):
    settings.lookup.interval = 20
    settings.browsers = [Browser(name="a", interval=170), Browser(name="b")]
    service = CaseService(browsers, settings, clock=clock)
    a, b = browsers.values()

    for i in range(4):
        await service.get_case(f"10000000{i}", VE, usage=usage)
        clock.now += 20
    assert sleeps == []
    assert [len(a.calls), len(b.calls)] == [1, 3]


async def test_lookup_queues_on_a_busy_browser_that_will_start_sooner(
    usage, browsers, settings, clock, monkeypatch
):
    settings.browsers = [
        Browser(name="a", interval=20),
        Browser(name="b", interval=170),
    ]
    service = CaseService(browsers, settings, clock=clock)
    a, b = browsers.values()
    sleeping, release = anyio.Event(), anyio.Event()

    async def held_sleep(delay: float) -> None:
        sleeping.set()
        await release.wait()
        clock.now += delay

    monkeypatch.setattr("eoir_api.service.anyio.sleep", held_sleep)
    for i in range(2):
        await service.get_case(f"10000000{i}", VE, usage=usage)
    clock.now += 15

    async with anyio.create_task_group() as tg:
        tg.start_soon(lambda: service.get_case("100000002", VE, usage=usage))
        await sleeping.wait()  # on a, 5 s short of its interval
        tg.start_soon(lambda: service.get_case("100000003", VE, usage=usage))
        await anyio.lowlevel.checkpoint()
        release.set()

    assert [len(a.calls), len(b.calls)] == [3, 1]


async def test_browser_captcha_cooldown_overrides_the_lookup_cooldown(
    usage, browsers, settings, clock
):
    settings.browsers = [Browser(name="a", captcha_cooldown=100), Browser(name="b")]
    service = CaseService(browsers, settings, clock=clock)
    a, b = browsers.values()
    a.error = b.error = CAPTCHA
    with pytest.raises(CaptchaError):
        await service.get_case(A_NUMBER, VE, usage=usage)
    a.error = b.error = None

    assert service.retry_after == 100
    clock.now += 101
    await service.get_case(A_NUMBER, VE, usage=usage)
    assert [len(a.calls), len(b.calls)] == [2, 1]


async def test_queue_guard_counts_a_browsers_own_interval(
    usage, browsers, settings, clock
):
    settings.browsers = [
        Browser(name="a", interval=120),
        Browser(name="b", interval=120),
    ]
    service = CaseService(browsers, settings, clock=clock)
    service._pending = 1  # 1 * 120s / 2 browsers = 60s > max_queue_wait (30s)

    with pytest.raises(QueueTimeoutError):
        await service.get_case(A_NUMBER, VE, usage=usage)


@pytest.mark.parametrize(
    "reason", [CaptchaError.Reason.NO_REQUEST, CaptchaError.Reason.CHALLENGE]
)
async def test_challenge_without_token_starts_a_cooldown(
    usage, multi_browser_service, browsers, reason
):
    a, b = browsers.values()
    a.error = CaptchaError("no token", reason=reason)
    await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    assert len(b.calls) == 1

    a.error = None
    await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert len(a.calls) == 1
    assert len(b.calls) == 2


async def test_missing_response_does_not_start_a_cooldown(
    usage, multi_browser_service, browsers
):
    a, b = browsers.values()
    a.error = CaptchaError("timed out", reason=CaptchaError.Reason.NO_RESPONSE)
    await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    assert len(b.calls) == 1

    a.error = None
    await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert len(a.calls) == 2


async def test_captcha_with_other_browser_in_cooldown_reports_its_retry_after(
    usage, multi_browser_service, browsers, clock
):
    a, b = browsers.values()
    a.error = CAPTCHA
    await multi_browser_service.get_case(A_NUMBER, VE, usage=usage)
    assert len(a.calls) == len(b.calls) == 1

    clock.now += 100
    b.error = CAPTCHA
    with pytest.raises(BrowserUnavailableError) as excinfo:
        await multi_browser_service.get_case("100000001", VE, usage=usage)
    assert excinfo.value.retry_after == 200


async def test_lookup_waiting_on_a_lock_skips_a_browser_that_entered_cooldown(
    usage, service, browser, settings, clock
):
    browser.error = CAPTCHA
    started, release = hold_lookups(browser)
    outcomes: list[type[Exception]] = []

    async def request(a_number: str) -> None:
        try:
            await service.get_case(a_number, VE, usage=usage)
        except (CaptchaError, BrowserUnavailableError) as exc:
            outcomes.append(type(exc))

    async with anyio.create_task_group() as tg:
        tg.start_soon(request, A_NUMBER)
        await started.wait()
        tg.start_soon(request, "100000001")  # queues on the browser's lock
        await anyio.lowlevel.checkpoint()
        release.set()

    assert outcomes == [CaptchaError, BrowserUnavailableError]


##### Browsers per lookup #####


@pytest.mark.parametrize(
    "reason", [CaptchaError.Reason.REJECTED, CaptchaError.Reason.NO_RESPONSE]
)
async def test_lookup_gives_up_after_max_browsers_fail_captcha(
    usage, master_hearing, settings, clock, reason
):
    a, b, c = (FakeACISBrowser(payload=master_hearing) for _ in "abc")
    service = CaseService({"a": a, "b": b, "c": c}, settings, clock=clock)
    a.error = b.error = c.error = CaptchaError("boom", reason=reason)
    with pytest.raises(CaptchaError):
        await service.get_case(A_NUMBER, VE, usage=usage)
    assert [len(a.calls), len(b.calls), len(c.calls)] == [1, 1, 0]
    assert service.retry_after == 0


def configure_browsers(settings, **browsers: tuple[str, str | None]) -> None:
    settings.browsers = [
        Browser(name=name, proxy=Proxy(server=server), group=group)
        for name, (server, group) in browsers.items()
    ]


async def test_retry_prefers_a_browser_in_another_group(
    usage, master_hearing, settings, clock
):
    configure_browsers(
        settings,
        a=("socks5://host-a:1081", "provider-a"),
        b=("socks5://host-b:1081", "provider-a"),
        c=("socks5://host-c:1081", "provider-b"),
    )
    a, b, c = (FakeACISBrowser(payload=master_hearing) for _ in "abc")
    service = CaseService({"a": a, "b": b, "c": c}, settings, clock=clock)
    a.error = CAPTCHA
    await service.get_case(A_NUMBER, VE, usage=usage)
    assert len(b.calls) == 0
    assert len(c.calls) == 1


async def test_retry_prefers_the_group_challenged_longest_ago(
    usage, master_hearing, settings, clock
):
    configure_browsers(
        settings,
        a=("socks5://host-a:1081", "provider-a"),
        b=("socks5://host-b:1081", "provider-b"),
        d=("socks5://host-d:1081", "provider-c"),
        c=("socks5://host-c:1081", "provider-b"),
        e=("socks5://host-e:1081", "provider-d"),
    )
    a, b, c, d, e = (FakeACISBrowser(payload=master_hearing) for _ in "abcde")
    service = CaseService(  # ties break on dict order: d before c
        {"a": a, "b": b, "d": d, "c": c, "e": e}, settings, clock=clock
    )
    a.error = b.error = d.error = CAPTCHA
    with pytest.raises(CaptchaError):  # a, then b: provider-b is now challenged
        await service.get_case(A_NUMBER, VE, usage=usage)

    await service.get_case("100000001", VE, usage=usage)  # d, then a retry

    assert len(c.calls) == 0
    assert len(e.calls) == 1


async def test_retry_ignores_challenges_older_than_two_cooldowns(
    usage, master_hearing, settings, clock, sleeps
):
    settings.browsers = [
        Browser(name="bad1", group="bad"),
        Browser(name="fast", group="fast"),
        Browser(name="slow", group="slow", interval=300),
        Browser(name="bad2", group="bad"),
    ]
    bad1, fast, slow, bad2 = (FakeACISBrowser(payload=master_hearing) for _ in range(4))
    service = CaseService(
        {"bad1": bad1, "fast": fast, "slow": slow, "bad2": bad2}, settings, clock=clock
    )
    await service.get_case("100000000", VE, usage=usage)  # bad1
    fast.error = CAPTCHA
    await service.get_case("100000001", VE, usage=usage)  # fast, then slow
    clock.now += 2 * settings.lookup.captcha_cooldown + 1
    fast.error = None
    bad1.error = bad2.error = CAPTCHA

    await service.get_case("100000002", VE, usage=usage)  # bad2, then a retry
    await service.get_case("100000003", VE, usage=usage)  # bad1, then a retry

    assert sleeps == []
    assert [len(fast.calls), len(slow.calls)] == [2, 2]


async def test_retry_falls_back_to_the_same_group(
    usage, master_hearing, settings, clock
):
    configure_browsers(
        settings,
        a=("socks5://host-a:1081", "provider-a"),
        b=("socks5://host-b:1081", "provider-a"),
    )
    a, b = (FakeACISBrowser(payload=master_hearing) for _ in "ab")
    service = CaseService({"a": a, "b": b}, settings, clock=clock)
    a.error = CAPTCHA
    await service.get_case(A_NUMBER, VE, usage=usage)
    assert len(b.calls) == 1
