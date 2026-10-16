from datetime import timedelta
from itertools import batched
from typing import Any

import httpx
from pydantic import TypeAdapter

from app.schemas.feed import FeedVideo
from app.youtube_client import YouTubeClient

MAX_UPLOAD_PAGES = 51
MAX_VIDEO_IDS_PER_REQUEST = 50
_duration_adapter = TypeAdapter(timedelta)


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

    channel_thumbnail_url = channel_info["thumbnails"]["default"]["url"]
    channel_videos: list[FeedVideo] = []

    for batch in batched(video_ids, MAX_VIDEO_IDS_PER_REQUEST):
        batch_videos = await youtube.get_video_details(list(batch))
        for video in batch_videos:
            channel_videos.append(_build_feed_video(video, channel_thumbnail_url))

    return channel_videos


def _build_feed_video(video: dict[str, Any], channel_thumbnail_url: str) -> FeedVideo:
    snippet = video["snippet"]
    thumbnails = snippet["thumbnails"]
    thumbnail = thumbnails.get("medium") or thumbnails["default"]
    duration = video["contentDetails"].get("duration")
    duration_seconds = int(_duration_adapter.validate_python(duration).total_seconds()) if duration else None

    return FeedVideo(
        id=video["id"],
        title=snippet["title"],
        thumbnail_url=thumbnail["url"],
        channel_id=snippet["channelId"],
        channel_title=snippet["channelTitle"],
        channel_thumbnail_url=channel_thumbnail_url,
        published_at=snippet["publishedAt"],
        scheduled_start_time=video.get("liveStreamingDetails", {}).get("scheduledStartTime"),
        duration_seconds=duration_seconds,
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

    video_ids = [item["contentDetails"]["videoId"] for item in page["items"]]
    next_page_token = page.get("nextPageToken") or None
    return video_ids, next_page_token
