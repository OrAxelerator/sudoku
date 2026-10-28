// Faux backend : ne résout rien. Il connaît la solution dès la génération
// et simule des déroulés crédibles pour pouvoir construire l'interface.

import { findConflicts } from '../lib/sudoku'
import type { Cells, Difficulty, SolveResult, SolverBackend, StepEvent } from './types'

const GIVENS: Record<Difficulty, number> = { facile: 40, moyen: 32, difficile: 26 }
const FRAME_MS = 16
const solutions = new Map<string, Cells>()

const rand = (min: number, max: number) => Math.floor(Math.random() * (max - min + 1)) + min
const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))
const fmt = (n: number) => n.toLocaleString('fr-FR')

function shuffle<T>(items: T[]): T[] {
  const a = [...items]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

function randomSolution(): Cells {
  const digits = shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9])
  const order = () => shuffle([0, 1, 2]).flatMap((band) => shuffle([0, 1, 2]).map((i) => band * 3 + i))
  const rows = order()
  const cols = order()
  return Array.from({ length: 81 }, (_, k) => {
    const r = rows[Math.floor(k / 9)]
    const c = cols[k % 9]
    return digits[(3 * (r % 3) + Math.floor(r / 3) + c) % 9]
  })
}

function wrongDigit(correct: number): number {
  const d = rand(1, 8)
  return d >= correct ? d + 1 : d
}

interface Simulation {
  /** Temps simulé consommé par une étape. */
  stepMs: number
  step: () => number[]
  finished: () => boolean
  snapshot: () => Omit<StepEvent, 'changed' | 'elapsedMs'>
  result: () => Omit<SolveResult, 'solver' | 'timeMs'>
}

function bruteforceSim(cells: Cells, solution: Cells): Simulation {
  const grid = [...cells]
  const empties = cells.flatMap((v, i) => (v === 0 ? [i] : []))
  let cursor = 0
  let attempts = 0
  let backtracks = 0
  let maxDepth = 0

  return {
    stepMs: 35,
    finished: () => cursor >= empties.length,
    step() {
      const idx = empties[cursor]
      attempts += rand(20, 140)
      const roll = Math.random()
      if (roll < 0.4) {
        grid[idx] = solution[idx]
        cursor++
        maxDepth = Math.max(maxDepth, cursor)
        return [idx]
      }
      if (roll < 0.53 && cursor > 0) {
        backtracks++
        grid[idx] = 0
        const cleared = [idx]
        const back = Math.min(cursor, rand(1, 3))
        for (let k = 0; k < back; k++) {
          cursor--
          grid[empties[cursor]] = 0
          cleared.push(empties[cursor])
        }
        return cleared
      }
      grid[idx] = wrongDigit(solution[idx])
      return [idx]
    },
    snapshot: () => ({
      grid: [...grid],
      attempts,
      progress: cursor / empties.length,
      focus: empties[cursor],
      meta: { depth: cursor, backtracks },
    }),
    result: () => ({
      solved: true,
      grid: [...grid],
      attempts,
      complexity: 'O(9ᵐ)',
      complexityNote: `m = ${empties.length} cases vides`,
      details: [
        { label: 'retours arrière', value: fmt(backtracks) },
        { label: 'profondeur max', value: `${maxDepth} / ${empties.length}` },
        { label: 'stratégie', value: 'DFS, ordre ligne par ligne' },
      ],
    }),
  }
}

function geneticSim(cells: Cells, solution: Cells): Simulation {
  const POPULATION = 150
  const MAX_GENERATIONS = 320
  const empties = cells.flatMap((v, i) => (v === 0 ? [i] : []))
  const grid = cells.map((v) => v || rand(1, 9))
  const fixed = new Set<number>()
  const rate = 0.02 + Math.random() * 0.025
  // ~1 fois sur 4, l'algo reste bloqué dans un minimum local.
  const ceiling = Math.random() < 0.25 ? Math.floor(empties.length * (0.85 + Math.random() * 0.1)) : empties.length
  let generation = 0

  const correctCount = () => empties.filter((i) => grid[i] === solution[i]).length
  const solved = () => fixed.size === empties.length

  return {
    stepMs: 55,
    finished: () => solved() || generation >= MAX_GENERATIONS,
    step() {
      generation++
      const changed: number[] = []
      for (const i of empties) {
        if (fixed.has(i)) continue
        if (fixed.size < ceiling && Math.random() < rate) {
          fixed.add(i)
          grid[i] = solution[i]
          changed.push(i)
        } else if (Math.random() < 0.35) {
          grid[i] = rand(1, 9)
          changed.push(i)
        }
      }
      return changed
    },
    snapshot: () => ({
      grid: [...grid],
      attempts: generation * POPULATION,
      progress: fixed.size / empties.length,
      meta: {
        generation,
        conflicts: findConflicts(grid).size,
        fitness: Math.round((100 * correctCount()) / empties.length),
      },
    }),
    result: () => ({
      solved: solved(),
      grid: [...grid],
      attempts: generation * POPULATION,
      complexity: 'O(G·P·n)',
      complexityNote: `G = ${generation}, P = ${POPULATION}, n = 81`,
      details: [
        { label: 'générations', value: `${generation} / ${MAX_GENERATIONS}` },
        { label: 'population', value: String(POPULATION) },
        { label: 'fitness finale', value: `${Math.round((100 * correctCount()) / empties.length)} %` },
        { label: 'conflits restants', value: String(findConflicts(grid).size) },
      ],
    }),
  }
}

export const mockBackend: SolverBackend = {
  name: 'mock-ts',

  async newGrid(difficulty) {
    await delay(220)
    const solution = randomSolution()
    const keep = new Set(shuffle([...Array(81).keys()]).slice(0, GIVENS[difficulty]))
    const id = crypto.randomUUID()
    solutions.set(id, solution)
    return {
      id,
      difficulty,
      givens: keep.size,
      cells: solution.map((v, i) => (keep.has(i) ? v : 0)),
    }
  },

  solve(puzzle, solver, { speed }, handlers) {
    const solution = solutions.get(puzzle.id)
    if (!solution) {
      queueMicrotask(() => handlers.onError?.('Grille inconnue du backend'))
      return () => {}
    }
    const sim = solver === 'bruteforce'
      ? bruteforceSim(puzzle.cells, solution)
      : solver === 'genetic' ? geneticSim(puzzle.cells, solution) : bruteforceSim(puzzle.cells, solution)
    const startedAt = performance.now()
    let simTime = 0

    const timer = setInterval(() => {
      const target = (performance.now() - startedAt) * speed
      const changed = new Set<number>()
      let steps = 0
      while (simTime + sim.stepMs <= target && !sim.finished() && steps < 500) {
        for (const i of sim.step()) changed.add(i)
        simTime += sim.stepMs
        steps++
      }
      if (steps === 0) return
      handlers.onStep({ ...sim.snapshot(), changed: [...changed], elapsedMs: simTime })
      if (sim.finished()) {
        clearInterval(timer)
        handlers.onDone({ solver, timeMs: simTime, ...sim.result() })
      }
    }, FRAME_MS)

    return () => clearInterval(timer)
  },
}
