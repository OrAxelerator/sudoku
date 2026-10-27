import type { Cells } from '../api/types'

const UNITS: number[][] = (() => {
  const units: number[][] = []
  for (let i = 0; i < 9; i++) {
    units.push(Array.from({ length: 9 }, (_, k) => i * 9 + k))
    units.push(Array.from({ length: 9 }, (_, k) => k * 9 + i))
    const r0 = Math.floor(i / 3) * 3
    const c0 = (i % 3) * 3
    units.push(Array.from({ length: 9 }, (_, k) => (r0 + Math.floor(k / 3)) * 9 + c0 + (k % 3)))
  }
  return units
})()

/** Indices des cases en doublon dans une ligne, colonne ou carré. */
export function findConflicts(grid: Cells): Set<number> {
  const conflicts = new Set<number>()
  for (const unit of UNITS) {
    const seen = new Map<number, number>()
    for (const i of unit) {
      const v = grid[i]
      if (!v) continue
      const prev = seen.get(v)
      if (prev !== undefined) {
        conflicts.add(prev)
        conflicts.add(i)
      } else {
        seen.set(v, i)
      }
    }
  }
  return conflicts
}

/** Index à plat de la k-ième case du carré b. */
export function boxCellIndex(box: number, k: number): number {
  const row = Math.floor(box / 3) * 3 + Math.floor(k / 3)
  const col = (box % 3) * 3 + (k % 3)
  return row * 9 + col
}
