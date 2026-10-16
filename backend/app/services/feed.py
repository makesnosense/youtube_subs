import asyncio
from datetime import UTC, datetime
from itertools import batched

import httpx

from app.schemas.feed import FeedVideo
from app.schemas.youtube import YouTubeChannelInfo, YouTubeVideo
from app.youtube_client import YouTubeClient

MAX_UPLOAD_PAGES = 51
MAX_VIDEO_IDS_PER_REQUEST = 50
MAX_CONCURRENT_CHANNELS = 3


async def get_feed(
    youtube: YouTubeClient,
    channel_ids: list[str],
    videos_per_channel: int,
) -> list[FeedVideo]:
    channel_slots = asyncio.Semaphore(MAX_CONCURRENT_CHANNELS)
    channel_tasks = []
    async with asyncio.TaskGroup() as group:
        for channel_id in channel_ids:
            channel_fetch = _fetch_channel_when_available(youtube, channel_id, videos_per_channel, channel_slots)
            channel_tasks.append(group.create_task(channel_fetch))

    videos = [video for task in channel_tasks for video in task.result()]
    now = datetime.now(UTC)
    return sorted(videos, key=lambda video: _get_feed_time(video, now), reverse=True)


async def _fetch_channel_when_available(
    youtube: YouTubeClient,
    channel_id: str,
    videos_limit: int,
    channel_slots: asyncio.Semaphore,
) -> list[FeedVideo]:
    async with channel_slots:
        return await get_channel_videos(youtube, channel_id, videos_limit)


def _get_feed_time(video: FeedVideo, now: datetime) -> datetime:
    if video.scheduled_start_time is not None and video.scheduled_start_time > now:
        return video.scheduled_start_time
    return video.published_at


async def get_channel_videos(
    youtube: YouTubeClient,
    channel_id: str,
    videos_limit: int,
) -> list[FeedVideo]:
    video_ids = await get_channel_video_ids(youtube, channel_id, videos_limit)
    if not video_ids:
        return []

    channel_info = await youtube.get_channel_info(channel_id)
    if channel_info is None:
        raise LookupError(f"YouTube channel not found: {channel_id}")

    channel_videos: list[FeedVideo] = []

    for batch in batched(video_ids, MAX_VIDEO_IDS_PER_REQUEST):
        batch_videos = await youtube.get_video_details(list(batch))
        for video in batch_videos:
            channel_videos.append(_build_feed_video(video, channel_info))

    return channel_videos


def _build_feed_video(video: YouTubeVideo, channel_info: YouTubeChannelInfo) -> FeedVideo:
    return FeedVideo(
        id=video.id,
        title=video.title,
        thumbnail_url=video.thumbnail_url,
        channel_id=channel_info.id,
        channel_title=channel_info.title,
        channel_thumbnail_url=channel_info.thumbnail_url,
        published_at=video.published_at,
        scheduled_start_time=video.scheduled_start_time,
        duration_seconds=int(video.duration.total_seconds()) if video.duration is not None else None,
    )


async def get_channel_video_ids(
    youtube: YouTubeClient,
    channel_id: str,
    videos_limit: int,
) -> list[str]:
    if videos_limit <= 0:
        return []

    channel_id_without_prefix = channel_id.removeprefix("UC")
    shorts_playlist_id = f"UUSH{channel_id_without_prefix}"
    uploads_playlist_id = f"UU{channel_id_without_prefix}"

    next_shorts_page_token: str | None = None
    next_uploads_page_token: str | None = None

    known_shorts_ids: set[str] = set()
    video_ids: list[str] = []

    for page_index in range(MAX_UPLOAD_PAGES):
        is_first_page = page_index == 0
        if is_first_page or next_shorts_page_token is not None:
            shorts_on_page, next_shorts_page_token = await _get_video_ids_from_playlist_page(
                youtube,
                shorts_playlist_id,
                page_token=next_shorts_page_token,
                allow_missing=True,
            )
            known_shorts_ids.update(shorts_on_page)

        # we get videos and livestreams
        uploads_on_page, next_uploads_page_token = await _get_video_ids_from_playlist_page(
            youtube,
            uploads_playlist_id,
            page_token=next_uploads_page_token,
        )

        non_short_uploads = [video_id for video_id in uploads_on_page if video_id not in known_shorts_ids]
        video_ids.extend(non_short_uploads)

        if len(video_ids) >= videos_limit or next_uploads_page_token is None:
            break

    return video_ids[:videos_limit]


async def _get_video_ids_from_playlist_page(
    youtube: YouTubeClient,
    playlist_id: str,
    page_token: str | None,
    *,
    allow_missing: bool = False,
) -> tuple[list[str], str | None]:
    try:
        page = await youtube.get_playlist_page(playlist_id, page_token)
    except httpx.HTTPStatusError as error:
        if allow_missing and error.response.status_code == 404:
            return [], None
        raise

    return page.video_ids, page.next_page_token or None
