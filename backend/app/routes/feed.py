import asyncio
import logging
from datetime import UTC, datetime
from os import environ, fstat
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time

from fastapi import APIRouter
from pydantic import TypeAdapter

from app.schemas.feed import FeedResponse, FeedVideo
from app.services.feed import get_feed as fetch_feed
from app.settings import BACKEND_DIR
from app.youtube_client import YouTubeClient

router = APIRouter()
logger = logging.getLogger(__name__)

REFRESH_INTERVAL_SECONDS = 60 * 60
FEED_FILE = Path(environ.get("FEED_DIR", BACKEND_DIR)) / "feed.json"
feed_adapter = TypeAdapter(list[FeedVideo])


@router.get("/feed")
def get_feed() -> FeedResponse:
    if not FEED_FILE.exists():
        return FeedResponse(last_refreshed_at=None, videos=[])

    with FEED_FILE.open("rb") as file:
        # read the timestamp and videos from the same file even if a refresh replaces it
        last_refreshed_at = datetime.fromtimestamp(fstat(file.fileno()).st_mtime, tz=UTC)
        videos = feed_adapter.validate_json(file.read())

    return FeedResponse(last_refreshed_at=last_refreshed_at, videos=videos)


async def refresh_feed_hourly(youtube: YouTubeClient) -> None:
    while True:
        try:
            if FEED_FILE.exists():
                age = time() - FEED_FILE.stat().st_mtime
                if age < REFRESH_INTERVAL_SECONDS:
                    await asyncio.sleep(REFRESH_INTERVAL_SECONDS - age)
                    continue

            await _refresh_feed(youtube)
        except Exception:
            logger.exception("Scheduled feed refresh failed")

        await asyncio.sleep(REFRESH_INTERVAL_SECONDS)


async def _refresh_feed(youtube: YouTubeClient) -> None:
    channels_file = BACKEND_DIR / "channels_list.txt"
    contents = await asyncio.to_thread(channels_file.read_text, encoding="utf-8")
    channel_ids = [entry.strip() for entry in contents.split(",") if entry.strip()]

    videos = await fetch_feed(youtube, channel_ids, videos_per_channel=10)
    await asyncio.to_thread(_save_feed, videos)


def _save_feed(videos: list[FeedVideo]) -> None:
    with TemporaryDirectory(dir=FEED_FILE.parent) as directory:
        temporary_file = Path(directory) / "feed.json"
        temporary_file.write_bytes(feed_adapter.dump_json(videos))
        temporary_file.replace(FEED_FILE)
