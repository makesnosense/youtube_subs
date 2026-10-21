from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI

from app.routes.feed import router as feed_router
from app.settings import get_youtube_api_key
from app.youtube_client import YouTubeClient, create_youtube_http_client


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with create_youtube_http_client(get_youtube_api_key()) as http:
        app.state.youtube = YouTubeClient(http)
        yield


app = FastAPI(lifespan=lifespan)

api_router = APIRouter(prefix="/api")
api_router.include_router(feed_router)

app.include_router(api_router)
