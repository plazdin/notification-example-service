from api.internal.email import router as email_router
from api.internal.notification import router
from fastapi import APIRouter

api_router = APIRouter()

api_router.include_router(router, tags=["Notification"], prefix="/notification")
api_router.include_router(email_router, tags=["Email"], prefix="/email")
