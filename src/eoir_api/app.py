from __future__ import annotations

import importlib.metadata
import logging
import sys
import time
from contextlib import asynccontextmanager
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import anyio
import msgspec
import sentry_sdk
import structlog
from acis_browser import ACISBrowser, CaptchaError
from litestar import Litestar, Request
from litestar.config.csrf import CSRFConfig
from litestar.datastructures import State
from litestar.di import Provide
from litestar.exceptions import HTTPException
from litestar.logging.config import (
    LoggingConfig,
    StructLoggingConfig,
    default_structlog_processors,
    default_structlog_standard_lib_processors,
)
from litestar.middleware.logging import LoggingMiddlewareConfig
from litestar.middleware.rate_limit import RateLimitConfig
from litestar.middleware.session.client_side import CookieBackendConfig
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import ScalarRenderPlugin
from litestar.openapi.spec import Components, SecurityScheme
from litestar.plugins.jinja import JinjaTemplateEngine
from litestar.plugins.problem_details import (
    ProblemDetailsConfig,
    ProblemDetailsException,
    ProblemDetailsPlugin,
)
from litestar.plugins.structlog import StructlogConfig, StructlogPlugin
from litestar.static_files import create_static_files_router
from litestar.template import TemplateConfig
from sentry_sdk.integrations.litestar import LitestarIntegration
from sqlspec import SQLSpec
from sqlspec.adapters.aiosqlite import AiosqliteConfig
from sqlspec.extensions.litestar import SQLSpecPlugin

from eoir_api.auth import SESSION_MAX_AGE, TenantAuthMiddleware
from eoir_api.exceptions import BrowserUnavailableError
from eoir_api.lib.openapi import BaseURLJsonRenderPlugin, DescribedTypedDictPlugin
from eoir_api.portal import PortalController, register_filters
from eoir_api.request_id import RequestIdMiddleware
from eoir_api.routes import ROUTE_HANDLERS
from eoir_api.service import CaseService
from eoir_api.settings import Proxy, Settings, Tenant
from eoir_api.usage import TenantUsage, UsageService, create_config

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Callable, Iterable, Mapping

    from litestar.plugins import PluginProtocol
    from patchright.async_api import ProxySettings
    from sentry_sdk._types import DataCollectionUserOptions

logger = structlog.get_logger()

HERE = Path(__file__).parent
SCHEMA_ASSETS_PATH = "/schema/assets"
FAVICON = (
    f'<link rel="icon" href="{SCHEMA_ASSETS_PATH}/favicon.ico" sizes="32x32">'
    f'<link rel="icon" href="{SCHEMA_ASSETS_PATH}/favicon.svg" type="image/svg+xml">'
)


##### Lifecycle hooks #####


def make_browser_lifespan(
    browsers: Mapping[str, ACISBrowser], idle_timeout: float
) -> Callable[[Litestar], Any]:
    check_interval = 60

    async def close_browser(name: str, browser: ACISBrowser) -> None:
        try:
            await browser.close()
        except Exception:
            logger.exception("browser close failed", browser=name)

    @asynccontextmanager
    async def browser_lifespan(_app: Litestar) -> AsyncGenerator[None]:
        async def reap_idle_browsers() -> None:
            while True:
                await anyio.sleep(check_interval)
                for name, browser in browsers.items():
                    idle = time.monotonic() - browser.last_used
                    if not browser.is_running or idle < idle_timeout:
                        continue
                    logger.info(
                        "browser idle, closing", browser=name, idle_seconds=round(idle)
                    )
                    await close_browser(name, browser)

        try:
            async with anyio.create_task_group() as tg:
                tg.start_soon(reap_idle_browsers)
                yield
                tg.cancel_scope.cancel()
        finally:
            async with anyio.create_task_group() as tg:
                for name, browser in browsers.items():
                    tg.start_soon(close_browser, name, browser)

    return browser_lifespan


def make_usage_lifespan(
    usage: UsageService, config: AiosqliteConfig
) -> Callable[[Litestar], Any]:
    prune_interval = 24 * 60 * 60

    @asynccontextmanager
    async def usage_lifespan(_app: Litestar) -> AsyncGenerator[None]:
        async def prune_daily() -> None:
            while True:
                try:
                    logger.info("usage.pruned", deleted=await usage.prune())
                except Exception:
                    logger.exception("usage prune failed")
                await anyio.sleep(prune_interval)

        await config.migrate_up(use_logger=True, summary_only=True)
        async with anyio.create_task_group() as tg:
            tg.start_soon(prune_daily)
            yield
            tg.cancel_scope.cancel()

    return usage_lifespan


##### App factory #####


API_DESCRIPTION = """\
An unofficial API for EOIR's [Automated Case Information System (ACIS)](https://acis.eoir.justice.gov/).

## Authentication

Authenticate by sending your API key in the `x-api-key` header.

## Retrying

Lookups run against a slow upstream. `429` and `503` responses are expected in normal operation, so clients must handle them.

**Always honor `Retry-After`.** Wait at least that long before sending the request again.

A `429` usually means too many lookups are pending, and the wait is typically seconds. If `code` is `rate_limited`, your key sent too many lookups in a short window, and the wait can be minutes. If `code` is `quota_exceeded`, your daily quota is used up, and the wait can be hours. A `503` means lookups are temporarily unavailable, and the wait can be seconds to minutes.

## Quota

Your key has a quota over a rolling 24-hour window. Check your usage in the [API Portal](/portal).

Your key may also have a rate limit over a short rolling window. Every lookup that isn't served from cache counts toward it, including lookups in progress and ones that fail with a `502` or `503`. Requests rejected with a `429` don't count.

## Errors

Errors are [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) problems,
sent as `application/problem+json` with `status`, `title` and `detail`. Some also have a `code`.

## Caching

Successful lookups are cached for 3 hours. Check `cached` and `retrieved_at` in the response. Set `refresh` to `true` to force a fresh lookup, which counts against quota.

## Python client

An official Python client is available [on PyPI](https://pypi.org/project/eoir-api-client/).

```console
pip install eoir-api-client
```

```python
import eoir_api_client

with eoir_api_client.Client(
    "{base_url}", "eoir_...",
) as client:
    result = client.lookup("123456789", "MX")
    print(result.case.name)
```

It raises `RetryLaterError` for `429` and `503`, with the wait in `retry_after`, and `QuotaExceededError` when the quota is used up.

See the [README](https://github.com/sloria/eoir-api/tree/main/packages/eoir-api-client#readme) for more documentation.
"""


def create_openapi_config() -> OpenAPIConfig:
    return OpenAPIConfig(
        title="EOIR Automated Case Information (ACIS) API",
        description=API_DESCRIPTION,
        version=importlib.metadata.version("eoir-api"),
        use_handler_docstrings=True,
        render_plugins=[
            ScalarRenderPlugin(
                css_url=f"{SCHEMA_ASSETS_PATH}/scalar.css",
                favicon=FAVICON,
                options={
                    "agent": {"disabled": True},
                    "showToolbar": "never",
                    "mcp": {"disabled": True},
                    "hideClientButton": True,
                    "withDefaultFonts": False,
                },
            ),
            BaseURLJsonRenderPlugin(),
        ],
        components=Components(
            security_schemes={
                "apiKey": SecurityScheme(
                    type="apiKey",
                    name="x-api-key",
                    security_scheme_in="header",
                )
            }
        ),
        security=[{"apiKey": []}],
    )


def is_expected_error(hint: Any) -> bool:
    exc_info = (hint or {}).get("exc_info")
    exc = exc_info[1] if exc_info else None
    while exc is not None:
        if isinstance(exc, (CaptchaError, BrowserUnavailableError)):
            return True
        exc = exc.__cause__
    return False


# Prevent A-Numbers from getting sent to Sentry
SENTRY_DATA_COLLECTION_OPTIONS: DataCollectionUserOptions = {
    "http_bodies": [],
    "stack_frame_variables": False,
    "user_info": False,
}


def scrub_sentry_event(event: Any, hint: Any) -> Any:
    # Captcha errors and cooldowns are expected, so don't send them to Sentry
    if is_expected_error(hint):
        return None
    request = event.get("request")
    if request:
        request.pop("data", None)
    return event


def to_problem_details(exc: HTTPException) -> ProblemDetailsException:
    """Describe an HTTP error as an RFC 9457 problem.

    A mapping in ``extra``, e.g. a ``code``, becomes top-level members.
    A 500's detail is withheld, as Litestar's default handler does.
    """
    title = HTTPStatus(exc.status_code).phrase
    return ProblemDetailsException(
        status_code=exc.status_code,
        title=title,
        detail=title if exc.status_code == 500 else exc.detail,
        extra=exc.extra,
        headers=exc.headers,
    )


def proxy_settings(proxy: Proxy | None) -> ProxySettings | None:
    if proxy is None:
        return None
    fields = msgspec.structs.asdict(proxy)
    return cast("ProxySettings", {k: v for k, v in fields.items() if v is not None})


def create_app(settings: Settings) -> Litestar:
    if settings.sentry.dsn:
        sentry_sdk.init(
            settings.sentry.dsn,
            data_collection=SENTRY_DATA_COLLECTION_OPTIONS,
            before_send=scrub_sentry_event,
            environment=settings.sentry.environment or None,
            integrations=[LitestarIntegration()],
        )

    logging.getLogger("uvicorn.access").addFilter(lambda _record: False)
    structlog_plugin = StructlogPlugin(
        config=StructlogConfig(
            structlog_logging_config=StructLoggingConfig(
                processors=default_structlog_processors(as_json=not is_tty()),
                standard_lib_logging_config=LoggingConfig(
                    formatters={
                        "standard": {
                            "()": structlog.stdlib.ProcessorFormatter,
                            "processors": [
                                structlog.stdlib.add_logger_name,
                                *default_structlog_standard_lib_processors(
                                    as_json=not is_tty()
                                ),
                            ],
                        }
                    }
                ),
            ),
            middleware_logging_config=LoggingMiddlewareConfig(
                request_log_fields=["path", "method"],
                response_log_fields=["status_code"],
            ),
        )
    )

    browsers = {
        b.name: ACISBrowser(
            profile_dir=settings.chrome.profiles_dir / b.name,
            proxy=proxy_settings(b.proxy),
            lookup_timeout=settings.lookup.timeout,
            lookup_attempts=settings.lookup.attempts,
            intercept=settings.lookup.intercept,
        )
        for b in settings.browsers
    }
    service = CaseService(browsers, settings)
    plugins: list[PluginProtocol] = [structlog_plugin]
    lifespan = [make_browser_lifespan(browsers, settings.chrome.idle_timeout)]
    return build_app(settings, service, plugins=plugins, lifespan=lifespan)


def client_ip(header: str | None) -> Callable[[Request], str]:
    def identify(request: Request) -> str:
        if header and (ip := request.headers.get(header)):
            return ip
        return request.client.host if request.client else "anonymous"

    return identify


def build_app(
    settings: Settings,
    service: CaseService,
    *,
    plugins: Iterable[PluginProtocol] = (),
    lifespan: Iterable[Callable[[Litestar], Any]] = (),
) -> Litestar:
    """Wire routes, auth and dependencies."""

    spec = SQLSpec()
    usage_config = spec.add_config(create_config(settings.usage.db_path))
    usage_service = UsageService(usage_config, settings.usage.retention_days)

    async def provide_service() -> CaseService:
        return service

    async def provide_tenants() -> list[Tenant]:
        return settings.tenants

    async def provide_usage(request: Request[Tenant, Any, State]) -> TenantUsage:
        return TenantUsage(
            usage_service, request.user, request_id=request.state.get("request_id")
        )

    route_handlers: list[Any] = [
        *ROUTE_HANDLERS,
        create_static_files_router(
            path=SCHEMA_ASSETS_PATH, directories=[HERE / "static"]
        ),
    ]
    middleware: list[Any] = []
    template_config = csrf = None
    if settings.portal is not None:
        api_paths = ["^/$", "^/cases", "^/healthz", "^/schema"]
        session = CookieBackendConfig(
            secret=settings.portal.session_key,
            key="session",
            httponly=True,
            samesite="lax",
            secure=not settings.debug,
            max_age=SESSION_MAX_AGE,
            exclude=api_paths,
        )
        csrf = CSRFConfig(
            secret=settings.portal.secret,
            cookie_httponly=True,
            cookie_secure=not settings.debug,
            exclude=api_paths,
        )
        login_limit = RateLimitConfig(
            rate_limit=("minute", 10),
            check_throttle_handler=lambda request: (
                request.method == "POST" and request.url.path == "/portal/login"
            ),
            set_rate_limit_headers=False,
            identifier_for_request=client_ip(settings.server.client_ip_header),
        )
        route_handlers.append(PortalController)
        # Session must go before TenantAuthMiddleware
        middleware += [login_limit.middleware, session.middleware]
        template_config = TemplateConfig(
            directory=HERE / "templates",
            engine=JinjaTemplateEngine,
            engine_callback=register_filters,
        )

    return Litestar(
        route_handlers=route_handlers,
        template_config=template_config,
        openapi_config=create_openapi_config(),
        middleware=[
            RequestIdMiddleware(),
            *middleware,
            TenantAuthMiddleware(settings.tenants),
        ],
        csrf_config=csrf,
        plugins=[
            SQLSpecPlugin(sqlspec=spec),
            DescribedTypedDictPlugin(),
            ProblemDetailsPlugin(
                ProblemDetailsConfig(
                    exception_to_problem_detail_map={HTTPException: to_problem_details}
                )
            ),
            *plugins,
        ],
        lifespan=[
            make_usage_lifespan(usage_service, usage_config),
            *lifespan,
        ],
        dependencies={
            "service": Provide(provide_service),
            "tenants": Provide(provide_tenants),
            "usage": Provide(provide_usage),
        },
        debug=settings.debug,
    )


def is_tty() -> bool:
    return bool(sys.stderr.isatty() or sys.stdout.isatty())
