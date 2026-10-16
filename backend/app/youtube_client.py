from typing import Any

import httpx


def create_youtube_http_client(api_key: str) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url="https://youtube.googleapis.com/youtube/v3/",
        headers={"X-Goog-Api-Key": api_key},
        timeout=10,
    )


class YouTubeClient:
    def __init__(self, http: httpx.AsyncClient) -> None:
        self._http = http

    async def _get(self, resource: str, params: dict[str, str]) -> dict[str, Any]:
        response = await self._http.get(resource, params=params)
        response.raise_for_status()
        data: dict[str, Any] = response.json()
        return data

    async def get_channel_info(self, channel_id: str) -> dict[str, Any] | None:
        data = await self._get("channels", {"part": "snippet", "id": channel_id})
        channels = data.get("items", [])
        if not channels:
            return None

        snippet: dict[str, Any] = channels[0]["snippet"]
        return snippet

    async def get_playlist_page(self, playlist_id: str, page_token: str | None = None) -> dict[str, Any]:
        params = {
            "part": "contentDetails",
            "playlistId": playlist_id,
            "maxResults": "50",
        }
        if page_token:
            params["pageToken"] = page_token

        return await self._get("playlistItems", params)

    async def get_video_details(self, video_ids: list[str]) -> list[dict[str, Any]]:
        if not video_ids:
            return []

        if len(video_ids) > 50:
            raise ValueError("YouTube accepts at most 50 video IDs per request")

        data = await self._get(
            "videos",
            {"part": "contentDetails,snippet,liveStreamingDetails", "id": ",".join(video_ids)},
        )
        videos: list[dict[str, Any]] = data.get("items", [])
        return videos
