import logging

import plugins.route_docs_permissions  # noqa: F401
from api.external_api import api_router as api_router_external
from api.internal_api import api_router as api_router_internal
from exceptions.exception_handler import register_exception_handlers
from fastapi import FastAPI
from helpers.sentry_helper import SentryHandler, filter_api_exception
from plugins.plugin_register import run_lifespan_hooks
from settings.project_settings import project_settings
from starlette.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Notification service",
    description="REST / WebSocket service to obtain realtime notificationss.",
    root_path=project_settings.RootPath,
    lifespan=run_lifespan_hooks,
)

# ==== Include external routes
app.include_router(api_router_external)

# ==== Include internal routes
app.include_router(api_router_internal, prefix="/internal")


# ==== Sentry
if project_settings.Environment.upper() in ["DEV", "PRD"]:
    SentryHandler.init(
        dsn=project_settings.SENTRY_DSN,
        environment=project_settings.Environment.upper(),
        before_send=filter_api_exception,
    )

register_exception_handlers(app, show_exceptions=project_settings.SHOW_EXCEPTIONS)

# ==== Logging
logger = logging.getLogger("app")
logger.addHandler(logging.StreamHandler())

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==== Exception handlers
if not project_settings.DEBUG:
    logger.setLevel(logging.INFO)
else:
    logger.setLevel(logging.DEBUG)
