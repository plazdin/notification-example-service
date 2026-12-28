from contextlib import asynccontextmanager

from api.deps import IsAuthorized
from fastapi import FastAPI
from settings.project_settings import project_settings as ps

from .plugin_register import lifespan_hook


def _iter_api_routes(app: FastAPI):
    """
    Iters over all API routes, compatible with FastAPI pre and post _IncludedRouter (>= 0.136).
    Yield: (route, effective_ctx)
      - route: Original APIRoute (has dependant)
      - effective_ctx: _EffectiveRouteContext | None (To modify description)
    """
    try:
        from fastapi.routing import _iter_routes_with_context  # pyright: ignore

        for route, ctx in _iter_routes_with_context(app.routes):
            yield route, ctx
    except ImportError:
        for route in app.routes:
            yield route, None


@lifespan_hook
@asynccontextmanager
async def _annotate_route_permissions(app: FastAPI):
    """
    Adds permission notation to route descriptions in all environments but not in production.
    """
    if not ps.Environment == "PRD":
        for route, ctx in _iter_api_routes(app):
            if hasattr(route, "dependant") and route.dependant and route.dependant.dependencies:
                required_permissions = []
                for sub_dependant in route.dependant.dependencies:
                    if isinstance(sub_dependant.call, IsAuthorized):
                        required_permissions.extend(sub_dependant.call.perms)
                        break
                if required_permissions:
                    permissions_fmt = ", ".join([f"`{p}`" for p in required_permissions])
                    extra_docs = f"\n\n--- \n🔒 **Permisos Requeridos:** {permissions_fmt}"
                    new_description = f"{route.description or ''}{extra_docs}"
                    route.description = new_description
                    if ctx is not None:
                        ctx.description = new_description
    yield
