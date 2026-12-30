import type { SyntheticEvent } from 'react'
import type { FeedVideo } from './feed'
import { formatRelativeTime } from './formatRelativeTime'

function handleAvatarError(event: SyntheticEvent<HTMLImageElement>) {
  const avatar = event.currentTarget
  const url = new URL(avatar.src)
  if (url.hostname === 'yt3.ggpht.com') {
    url.hostname = 'yt3.googleusercontent.com'
    avatar.src = url.href
    return
  }

  avatar.hidden = true
}

function formatDuration(seconds: number) {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const clockSeconds = String(seconds % 60).padStart(2, '0')
  if (hours > 0) {
    return `${hours}:${String(minutes).padStart(2, '0')}:${clockSeconds}`
  }
  return `${minutes}:${clockSeconds}`
}

export function VideoRow({ video }: { video: FeedVideo }) {
  const watchUrl = `https://www.youtube.com/watch?v=${encodeURIComponent(video.id)}`
  const scheduledStart = video.scheduled_start_time
  const now = Date.now()
  const upcoming = scheduledStart && Date.parse(scheduledStart) > now
  const displayTime = upcoming ? scheduledStart : video.published_at

  return (
    <tr>
      <td className="preview">
        <a href={watchUrl} tabIndex={-1} aria-hidden="true">
          <img className="video-thumbnail" src={video.thumbnail_url} alt="" loading="lazy" />
        </a>
      </td>
      <td className="video-title-all-videos">
        <a href={watchUrl}>{video.title}</a>
        <a className="channel-link" href={`https://www.youtube.com/channel/${video.channel_id}`}>
          <img
            key={video.channel_thumbnail_url}
            className="userpic-near-video"
            src={video.channel_thumbnail_url}
            alt=""
            loading="lazy"
            onError={handleAvatarError}
          />
          {video.channel_title}
        </a>
      </td>
      <td className="date-time">
        {upcoming && 'Starts '}
        <time dateTime={displayTime}>{formatRelativeTime(displayTime, now)}</time>
      </td>
      <td className="duration">
        {video.duration_seconds !== null && formatDuration(video.duration_seconds)}
      </td>
    </tr>
  )
}
