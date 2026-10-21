import asyncio
import json

from fastapi import APIRouter, Request

from app.schemas.feed import FeedVideo
from app.services.feed import get_feed as fetch_feed
from app.settings import BACKEND_DIR

router = APIRouter()


@router.get("/feed")
def get_feed():
    data_file = BACKEND_DIR / "data.json"

    with data_file.open(encoding="utf-8") as file:
        return json.load(file)


@router.post("/feed/refresh")
async def refresh_feed(request: Request) -> list[FeedVideo]:
    channels_file = BACKEND_DIR / "channels_list.txt"
    contents = await asyncio.to_thread(channels_file.read_text, encoding="utf-8")
    channel_ids = [entry.strip() for entry in contents.split(",") if entry.strip()]

    return await fetch_feed(request.app.state.youtube, channel_ids, videos_per_channel=10)
