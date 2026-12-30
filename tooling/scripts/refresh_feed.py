import asyncio

from app.routes.feed import _refresh_feed
from app.settings import get_youtube_api_key
from app.youtube_client import YouTubeClient, create_youtube_http_client


async def main() -> None:
    async with create_youtube_http_client(get_youtube_api_key()) as http:
        await _refresh_feed(YouTubeClient(http))

    print("Feed refreshed.")


if __name__ == "__main__":
    asyncio.run(main())
