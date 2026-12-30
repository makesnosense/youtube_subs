from pydantic import AwareDatetime, BaseModel, Field


class FeedVideo(BaseModel):
    id: str
    title: str
    thumbnail_url: str
    channel_id: str
    channel_title: str
    channel_thumbnail_url: str
    published_at: AwareDatetime
    scheduled_start_time: AwareDatetime | None = None
    duration_seconds: int | None = Field(default=None, ge=0)


class FeedResponse(BaseModel):
    last_refreshed_at: AwareDatetime | None
    videos: list[FeedVideo]
