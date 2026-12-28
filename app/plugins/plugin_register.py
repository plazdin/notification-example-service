from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from typing import Any

from fastapi import FastAPI

_lifespan_hooks: list[Any] = []


def lifespan_hook(func: Any) -> Any:
    """Register an @asynccontextmanager as a lifespan plugin."""
    _lifespan_hooks.append(func)
    return func


@asynccontextmanager
async def run_lifespan_hooks(app: FastAPI) -> AsyncIterator[None]:
    """AsyncExitStack that enters all registered lifespan hooks."""
    async with AsyncExitStack() as stack:
        for hook in _lifespan_hooks:
            await stack.enter_async_context(hook(app))
        yield
