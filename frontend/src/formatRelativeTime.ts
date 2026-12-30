const relativeTimeFormat = new Intl.RelativeTimeFormat('en')

export function formatRelativeTime(timestamp: string, now: number) {
  const difference = Date.parse(timestamp) - now
  const seconds = Math.floor(Math.abs(difference) / 1000)

  function format(unit: Intl.RelativeTimeFormatUnit, secondsPerUnit: number) {
    const count = Math.floor(seconds / secondsPerUnit)
    return relativeTimeFormat.format(difference > 0 ? count : -count, unit)
  }

  if (seconds < 60) return format('second', 1)
  if (seconds < 2 * 3600) return format('minute', 60)
  if (seconds < 24 * 3600) return format('hour', 3600)
  if (seconds < 14 * 86400) return format('day', 86400)
  if (seconds < 60 * 86400) return format('week', 7 * 86400)
  if (seconds < 2 * 365 * 86400) return format('month', 30 * 86400)
  return format('year', 365 * 86400)
}
