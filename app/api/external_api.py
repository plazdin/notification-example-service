from api.external import notification
from fastapi import APIRouter

api_router = APIRouter()

# External
api_router.include_router(notification.router, tags=["Notifications"], prefix="/notifications")
api_router.include_router(notification.ws_router, prefix="/ws")
