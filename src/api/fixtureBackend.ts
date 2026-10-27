import type { Difficulty, Puzzle, SolveHandlers, SolveOptions, SolverBackend, SolverId, SolveResult, StepEvent } from './types'

interface FixtureRun {
  steps: StepEvent[]
  result: SolveResult
}

interface FixtureFile {
  puzzle: Puzzle
  runs: Record<SolverId, FixtureRun>
}

interface FixtureIndex {
  fixtures: Puzzle[]
}

const fixtures = new Map<string, FixtureFile>()
let indexPromise: Promise<FixtureIndex> | undefined

function dataUrl(path: string): string {
  return `${import.meta.env.BASE_URL}data/${path}`
}

async function getIndex(): Promise<FixtureIndex> {
  indexPromise ??= fetch(dataUrl('index.json')).then(async (response) => {
    if (!response.ok) throw new Error(`Impossible de charger l'index des grilles (${response.status}).`)
    return response.json() as Promise<FixtureIndex>
  })
  return indexPromise
}

async function getFixture(id: string): Promise<FixtureFile> {
  const cached = fixtures.get(id)
  if (cached) return cached
  const response = await fetch(dataUrl(`${id}.json`))
  if (!response.ok) throw new Error(`Grille préenregistrée introuvable : ${id}`)
  const fixture = await response.json() as FixtureFile
  fixtures.set(id, fixture)
  return fixture
}

export const fixtureBackend: SolverBackend = {
  name: 'démo préenregistrée',

  async newGrid(difficulty: Difficulty): Promise<Puzzle> {
    const index = await getIndex()
    const choices = index.fixtures.filter((puzzle) => puzzle.difficulty === difficulty)
    if (choices.length === 0) throw new Error(`Aucune grille préenregistrée pour « ${difficulty} ».`)
    const puzzle = choices[Math.floor(Math.random() * choices.length)]
    await getFixture(puzzle.id)
    return puzzle
  },

  solve(puzzle: Puzzle, solver: SolverId, options: SolveOptions, handlers: SolveHandlers) {
    let cancelled = false
    let timer: number | undefined

    const replay = (steps: StepEvent[], result: SolveResult, index: number) => {
      if (cancelled) return
      if (index >= steps.length) {
        handlers.onDone(result)
        return
      }
      handlers.onStep(steps[index])
      timer = window.setTimeout(() => replay(steps, result, index + 1), 28 / options.speed)
    }

    void getFixture(puzzle.id).then((fixture) => {
      if (cancelled) return
      const run = fixture.runs[solver]
      replay(run.steps, run.result, 0)
    }).catch((error: unknown) => {
      if (!cancelled) handlers.onError?.(error instanceof Error ? error.message : String(error))
    })

    return () => {
      cancelled = true
      if (timer !== undefined) window.clearTimeout(timer)
    }
  },
}
