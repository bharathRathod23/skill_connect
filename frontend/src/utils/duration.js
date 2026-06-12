// Duration helpers — the API always speaks minutes; the UI speaks human.

export const DURATION_UNITS = [
  { value: 'minutes', label: 'Minutes', inMinutes: 1 },
  { value: 'hours',   label: 'Hours',   inMinutes: 60 },
  { value: 'days',    label: 'Days',    inMinutes: 1440 },
]

export function toMinutes(value, unit) {
  const u = DURATION_UNITS.find(u => u.value === unit) ?? DURATION_UNITS[0]
  return Math.round(Number(value) * u.inMinutes)
}

// 45 -> "45 min" · 60 -> "1 hr" · 150 -> "2.5 hrs" · 1440 -> "1 day" · 4320 -> "3 days"
export function formatDuration(minutes) {
  const m = Number(minutes)
  if (!m || m <= 0) return '—'
  if (m % 1440 === 0) {
    const d = m / 1440
    return d === 1 ? '1 day' : `${d} days`
  }
  if (m >= 60) {
    const h = m / 60
    const shown = Number.isInteger(h) ? h : Math.round(h * 10) / 10
    return shown === 1 ? '1 hr' : `${shown} hrs`
  }
  return `${m} min`
}
