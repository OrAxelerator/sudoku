export function fmtTime(ms: number): string {
  return `${(ms / 1000).toFixed(4).padStart(7, '0')} s`
}

export function fmtInt(n: number): string {
  return n.toLocaleString('fr-FR')
}
