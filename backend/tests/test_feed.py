from unittest import IsolatedAsyncioTestCase

import httpx

from app.services.feed import get_channel_video_ids
from app.youtube_client import YouTubeClient


def mock_get_playlist_page_with_shorts(request: httpx.Request) -> httpx.Response:
    full_page_of_shorts = [f"short-{index}" for index in range(50)]
    simulated_youtube_responses = {
        ("UUSHexample", None): (full_page_of_shorts, "older-shorts"),
        ("UUexample", None): (full_page_of_shorts, "older-uploads"),
        ("UUSHexample", "older-shorts"): (["another-short"], None),
        ("UUexample", "older-uploads"): (["first", "another-short", "second"], None),
    }

    params = request.url.params
    video_ids, next_token = simulated_youtube_responses[params["playlistId"], params.get("pageToken")]
    return build_mock_youtube_playlist_page_response(video_ids, next_token)


def mock_get_playlist_page_without_shorts(request: httpx.Request) -> httpx.Response:
    if request.url.params["playlistId"] == "UUSHexample":
        return build_mock_youtube_playlist_page_response([])

    return build_mock_youtube_playlist_page_response(["first", "second", "third"])


def mock_get_playlist_page_with_missing_shorts_playlist(request: httpx.Request) -> httpx.Response:
    if request.url.params["playlistId"] == "UUSHexample":
        return httpx.Response(404)

    return build_mock_youtube_playlist_page_response(["channel-upload"])


def mock_get_playlist_page_with_missing_uploads_playlist(request: httpx.Request) -> httpx.Response:
    if request.url.params["playlistId"] == "UUexample":
        return httpx.Response(404)

    return build_mock_youtube_playlist_page_response([])


def build_mock_youtube_playlist_page_response(video_ids: list[str], next_token: str | None = None) -> httpx.Response:
    items = [{"contentDetails": {"videoId": video_id}} for video_id in video_ids]
    page: dict[str, object] = {"items": items}
    if next_token:
        page["nextPageToken"] = next_token
    return httpx.Response(200, json=page)


class ChannelVideosTest(IsolatedAsyncioTestCase):
    async def test_skips_a_full_page_of_shorts_and_filters_shorts_on_the_next_page(self) -> None:
        transport = httpx.MockTransport(mock_get_playlist_page_with_shorts)
        async with httpx.AsyncClient(base_url="https://youtube.test/", transport=transport) as http:
            video_ids = await get_channel_video_ids(YouTubeClient(http), "UCexample", videos_limit=2)

        self.assertEqual(video_ids, ["first", "second"])

    async def test_returns_only_the_first_two_of_three_uploads_when_the_limit_is_two(self) -> None:
        transport = httpx.MockTransport(mock_get_playlist_page_without_shorts)
        async with httpx.AsyncClient(base_url="https://youtube.test/", transport=transport) as http:
            video_ids = await get_channel_video_ids(YouTubeClient(http), "UCexample", videos_limit=2)

        self.assertEqual(video_ids, ["first", "second"])

    async def test_returns_uploads_when_the_shorts_playlist_is_missing(self) -> None:
        transport = httpx.MockTransport(mock_get_playlist_page_with_missing_shorts_playlist)
        async with httpx.AsyncClient(base_url="https://youtube.test/", transport=transport) as http:
            video_ids = await get_channel_video_ids(YouTubeClient(http), "UCexample", videos_limit=10)

        self.assertEqual(video_ids, ["channel-upload"])

    async def test_raises_404_when_the_uploads_playlist_is_missing(self) -> None:
        transport = httpx.MockTransport(mock_get_playlist_page_with_missing_uploads_playlist)
        async with httpx.AsyncClient(base_url="https://youtube.test/", transport=transport) as http:
            with self.assertRaises(httpx.HTTPStatusError) as raised_error:
                await get_channel_video_ids(YouTubeClient(http), "UCexample", videos_limit=10)

        self.assertEqual(raised_error.exception.response.status_code, 404)
