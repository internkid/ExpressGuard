export function formatUtc(value: string | null | undefined): string {
  if (!value) return 'Not present'

  const trimmed = value.replace(/(\.\d{3})\d+/, '$1')
  const hasZone = /(Z|[+-]\d{2}:?\d{2})$/i.test(trimmed)
  const date = new Date(hasZone ? trimmed : `${trimmed}Z`)

  if (Number.isNaN(date.getTime())) return value

  return `${date.toISOString().slice(0, 19).replace('T', ' ')} UTC`
}