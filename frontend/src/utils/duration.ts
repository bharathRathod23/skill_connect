export const DURATION_UNITS = [
  { value: 'minutes', label: 'Minutes' },
  { value: 'hours',   label: 'Hours'   },
] as const

export type DurationUnit = typeof DURATION_UNITS[number]['value']

export function toMinutes(value: string | number, unit: DurationUnit): number {
  const n = Number(value)
  return unit === 'hours' ? Math.round(n * 60) : Math.round(n)
}

export function formatDuration(minutes: number): string {
  if (!minutes) return '—'
  if (minutes < 60) return `${minutes} min`
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return m ? `${h}h ${m}m` : `${h}h`
}
