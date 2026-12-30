export type FeedVideo = {
  id: string
  title: string
  thumbnail_url: string
  channel_id: string
  channel_title: string
  channel_thumbnail_url: string
  published_at: string
  scheduled_start_time: string | null
  duration_seconds: number | null
}

export type Feed = {
  last_refreshed_at: string | null
  videos: FeedVideo[]
}
