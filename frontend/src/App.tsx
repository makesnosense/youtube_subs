import { useEffect, useState } from 'react'
import type { Feed } from './feed'
import { formatRelativeTime } from './formatRelativeTime'
import { VideoRow } from './VideoRow'
import yourSubsLogo from './your-subs.svg'

export default function App() {
  const [feed, setFeed] = useState<Feed | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    const controller = new AbortController()

    async function loadFeed() {
      try {
        const response = await fetch('/api/feed', { signal: controller.signal })
        if (!response.ok) throw new Error(`Feed request failed (${response.status})`)
        const data: Feed = await response.json()
        setFeed(data)
      } catch {
        if (!controller.signal.aborted) setFailed(true)
      }
    }

    loadFeed()
    return () => controller.abort()
  }, [])

  return (
    <main>
      <header className="feed-header">
        <h1 className="pretty-title">
          <img src={yourSubsLogo} alt="YourSubs" width="210" height="40" />
        </h1>
        {feed?.last_refreshed_at && (
          <p className="refresh-time">
            Last refreshed{' '}
            <time dateTime={feed.last_refreshed_at}>
              {formatRelativeTime(feed.last_refreshed_at, Date.now())}
            </time>
          </p>
        )}
      </header>
      {failed && <p role="alert">Couldn’t load the feed. Try reloading the page.</p>}
      {!failed && !feed && <p role="status">Loading subscriptions…</p>}
      {feed && (
        <>
          {!feed.last_refreshed_at && (
            <p role="status">Waiting for the first feed refresh.</p>
          )}
          {feed.videos.length > 0 ? (
            <div className="all-videos">
              <table className="styled-table" aria-label="Subscription videos">
                <tbody>
                  {feed.videos.map(video => <VideoRow key={video.id} video={video} />)}
                </tbody>
              </table>
            </div>
          ) : feed.last_refreshed_at && <p>No videos found.</p>}
        </>
      )}
    </main>
  )
}
