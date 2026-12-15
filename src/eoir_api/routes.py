from __future__ import annotations

import math
from typing import Annotated, Any

import msgspec
import structlog
from acis_browser import (
    BrowserLostError,
    CaptchaError,
    CaseNotFoundError,
    CaseUnavailableError,
    InvalidNationalityError,
    UpstreamError,
)
from acis_core.a_numbers import InvalidANumberError, normalize_a_number
from acis_core.nationalities import UnknownNationalityError, resolve
from litestar import Response, get, post
from litestar.di import NamedDependency
from litestar.exceptions import (
    ClientException,
    HTTPException,
    NotFoundException,
    ServiceUnavailableException,
    TooManyRequestsException,
)
from litestar.openapi import ResponseSpec
from litestar.params import JSONBody
from litestar.status_codes import (
    HTTP_200_OK,
    HTTP_422_UNPROCESSABLE_ENTITY,
    HTTP_502_BAD_GATEWAY,
)

from eoir_api.exceptions import (
    BrowserUnavailableError,
    QueueTimeoutError,
    TenantLimitError,
)
from eoir_api.service import Case, CaseService
from eoir_api.usage import TenantUsage

logger = structlog.get_logger()


##### Errors and response models #####


class UnprocessableContentException(ClientException):
    status_code = HTTP_422_UNPROCESSABLE_ENTITY


class BadGatewayException(HTTPException):
    status_code = HTTP_502_BAD_GATEWAY


class CaseLookup(msgspec.Struct, forbid_unknown_fields=True):
    a_number: Annotated[
        str, msgspec.Meta(description='A-Number. Leading "A" and dashes are ignored.')
    ]
    nationality: Annotated[
        str,
        msgspec.Meta(
            description="EOIR nationality code or country name. See the Nationality dropdown on https://acis.eoir.justice.gov/ for the full list.",
        ),
    ]
    refresh: Annotated[
        bool, msgspec.Meta(description="Bypass the cache and force a fresh lookup.")
    ] = False


class ErrorResponse(msgspec.Struct):
    """An RFC 9457 problem."""

    status: int
    title: str
    detail: str
    code: str | None = None


class BadRequest(ErrorResponse):
    extra: Annotated[
        list[dict[str, Any]] | None,
        msgspec.Meta(description="Validation errors, when the body is malformed."),
    ] = None


def error_spec(model: type[ErrorResponse], description: str) -> ResponseSpec:
    return ResponseSpec(
        model,
        description=description,
        generate_examples=False,
        media_type="application/problem+json",
    )


ERROR_RESPONSES = {
    400: error_spec(
        BadRequest, "Invalid A-Number, unknown nationality, or malformed body"
    ),
    401: error_spec(ErrorResponse, "Invalid or missing `x-api-key` header"),
    404: error_spec(
        ErrorResponse,
        "No case for that A-Number (`case_not_found`), or none with that "
        "nationality (`nationality_mismatch`)",
    ),
    422: error_spec(
        ErrorResponse, "The case exists but ACIS won't release information for it"
    ),
    429: error_spec(
        ErrorResponse,
        "Too many pending lookups, too many lookups in a short window "
        "(`rate_limited`), or daily quota exceeded (`quota_exceeded`)",
    ),
    502: error_spec(ErrorResponse, "ACIS returned an unexpected response"),
    503: error_spec(
        ErrorResponse, "Lookups temporarily unavailable. Retry after `Retry-After`."
    ),
}


##### Route handlers #####


UNAVAILABLE_DETAIL = "Lookup temporarily unavailable. Retry later."


def retry_after_header(seconds: float) -> dict[str, str]:
    return {"Retry-After": str(max(1, round(seconds)))}


async def quota_headers(usage: TenantUsage) -> dict[str, str]:
    quota = await usage.quota()
    if quota is None:
        return {}
    logger.info(
        "lookup.quota", quota_limit=quota.limit, quota_remaining=quota.remaining
    )
    return {
        "X-RateLimit-Limit": str(quota.limit),
        "X-RateLimit-Remaining": str(quota.remaining),
        "X-RateLimit-Reset": str(math.ceil(quota.reset_at.timestamp())),
    }


@get("/", exclude_from_auth=True, include_in_schema=False, sync_to_thread=False)
def index() -> dict[str, str]:
    return {"docs": "/schema", "openapi": "/schema/openapi.json"}


@get(
    "/healthz",
    media_type="text/plain",
    exclude_from_auth=True,
    include_in_schema=False,
    sync_to_thread=False,
)
def health() -> Response:
    return Response("ok", status_code=200)


@post(
    "/cases/lookup",
    status_code=HTTP_200_OK,
    responses=ERROR_RESPONSES,
    summary="Look up a case",
    response_description="The case, with the raw ACIS payload",
)
async def lookup_case(
    *,
    data: JSONBody[CaseLookup],
    service: NamedDependency[CaseService],
    usage: NamedDependency[TenantUsage],
) -> Response[Case]:
    """Look up case information for an A-Number and nationality."""
    try:
        case = await fetch_case(service, usage, data)
    except HTTPException as exc:
        exc.headers = {**(exc.headers or {}), **await quota_headers(usage)}
        raise
    return Response(case, headers=await quota_headers(usage))


async def fetch_case(
    service: CaseService, usage: TenantUsage, data: CaseLookup
) -> Case:
    try:
        cleaned = normalize_a_number(data.a_number)
    except InvalidANumberError as exc:
        raise ClientException(str(exc)) from exc

    try:
        resolved = resolve(data.nationality)
    except UnknownNationalityError as exc:
        raise ClientException(str(exc)) from exc

    try:
        return await service.get_case(
            cleaned, resolved, usage=usage, refresh=data.refresh
        )
    except CaseNotFoundError as exc:
        logger.info("case.not_found")
        raise NotFoundException(
            "No case found for that A-Number.", extra={"code": "case_not_found"}
        ) from exc
    except InvalidNationalityError as exc:
        logger.info("case.invalid_nationality")
        raise NotFoundException(
            "No case found for that A-Number with that nationality code.",
            extra={"code": "nationality_mismatch"},
        ) from exc
    except CaseUnavailableError as exc:
        logger.info("case.unavailable")
        raise UnprocessableContentException(str(exc)) from exc
    except TenantLimitError as exc:
        raise TooManyRequestsException(
            str(exc),
            headers=retry_after_header(exc.retry_after),
            extra={"code": exc.code},
        ) from exc
    except QueueTimeoutError as exc:
        if exc.max_concurrency is not None:
            logger.info("case.tenant_capped", max_concurrency=exc.max_concurrency)
        else:
            logger.info("case.queue_full", error=str(exc))
        raise TooManyRequestsException(
            "Too many pending lookups. Retry later.",
            headers=retry_after_header(service.avg_lookup_seconds),
        ) from exc
    except CaptchaError as exc:
        logger.warning("case.captcha_error", reason=exc.reason)
        raise ServiceUnavailableException(
            UNAVAILABLE_DETAIL, headers=retry_after_header(service.retry_after)
        ) from exc
    except BrowserUnavailableError as exc:
        logger.info("case.browsers_unavailable", retry_after=round(exc.retry_after))
        raise ServiceUnavailableException(
            UNAVAILABLE_DETAIL, headers=retry_after_header(exc.retry_after)
        ) from exc
    except BrowserLostError as exc:
        logger.warning("case.browser_lost", error=str(exc))
        raise ServiceUnavailableException(
            UNAVAILABLE_DETAIL, headers=retry_after_header(1)
        ) from exc
    except UpstreamError as exc:
        logger.warning("case.upstream_error", error=str(exc))
        raise BadGatewayException("EOIR lookup failed.") from exc


ROUTE_HANDLERS = [index, health, lookup_case]
