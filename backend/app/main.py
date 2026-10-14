from fastapi import APIRouter, FastAPI

from app.routes.feed import router as feed_router

app = FastAPI()

api_router = APIRouter(prefix="/api")
api_router.include_router(feed_router)

app.include_router(api_router)
