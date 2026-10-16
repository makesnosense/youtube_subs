from datetime import timedelta

from pydantic import AliasChoices, AliasPath, AwareDatetime, BaseModel, Field


class YouTubeListResponse[T](BaseModel):
    items: list[T]


class YouTubeChannelInfo(BaseModel):
    id: str
    title: str = Field(validation_alias=AliasPath("snippet", "title"))
    thumbnail_url: str = Field(validation_alias=AliasPath("snippet", "thumbnails", "default", "url"))


class YouTubeVideo(BaseModel):
    id: str
    title: str = Field(validation_alias=AliasPath("snippet", "title"))
    thumbnail_url: str = Field(
        validation_alias=AliasChoices(
            AliasPath("snippet", "thumbnails", "medium", "url"),
            AliasPath("snippet", "thumbnails", "default", "url"),
        )
    )
    published_at: AwareDatetime = Field(validation_alias=AliasPath("snippet", "publishedAt"))
    duration: timedelta | None = Field(default=None, validation_alias=AliasPath("contentDetails", "duration"))
    scheduled_start_time: AwareDatetime | None = Field(
        default=None, validation_alias=AliasPath("liveStreamingDetails", "scheduledStartTime")
    )


class YouTubePlaylistItem(BaseModel):
    video_id: str = Field(validation_alias=AliasPath("contentDetails", "videoId"))


class YouTubePlaylistPage(BaseModel):
    items: list[YouTubePlaylistItem]
    next_page_token: str | None = Field(default=None, validation_alias="nextPageToken")

    @property
    def video_ids(self) -> list[str]:
        return [item.video_id for item in self.items]
