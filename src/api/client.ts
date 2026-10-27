import type { Difficulty, Puzzle, SolveHandlers, SolveOptions, SolverId, SolverBackend, StepEvent, SolveResult } from './types'
import { fixtureBackend } from './fixtureBackend'

async function readError(response: Response): Promise<string> {
  const body = await response.json().catch(() => ({})) as { error?: string }
  return body.error ?? `Erreur du serveur (${response.status})`
}

export const flaskBackend: SolverBackend = {
  name: 'flask',

  async newGrid(difficulty: Difficulty): Promise<Puzzle> {
    const response = await fetch('/api/grid', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ difficulty }),
    })
    if (!response.ok) throw new Error(await readError(response))
    return response.json() as Promise<Puzzle>
  },

  solve(puzzle: Puzzle, solver: SolverId, options: SolveOptions, handlers: SolveHandlers) {
    const controller = new AbortController()
    void (async () => {
      try {
        const response = await fetch('/api/solve', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ solver, cells: puzzle.cells, speed: options.speed }),
          signal: controller.signal,
        })
        if (!response.ok) throw new Error(await readError(response))
        if (!response.body) throw new Error('Le serveur ne fournit pas de flux de résolution.')

        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let pending = ''
        let completed = false
        const handleLine = (line: string) => {
          if (!line.trim()) return
          const message = JSON.parse(line) as ({ type: 'step' } & StepEvent) | { type: 'done'; result: SolveResult }
          if (message.type === 'step') handlers.onStep(message)
          else {
            completed = true
            handlers.onDone(message.result)
          }
        }

        while (!controller.signal.aborted) {
          const { value, done } = await reader.read()
          pending += decoder.decode(value, { stream: !done })
          const lines = pending.split('\n')
          pending = lines.pop() ?? ''
          lines.forEach(handleLine)
          if (done) break
        }
        if (pending.trim()) handleLine(pending)
        if (!completed && !controller.signal.aborted) throw new Error('Le flux de résolution est incomplet.')
      } catch (error) {
        if (!controller.signal.aborted) handlers.onError?.(error instanceof Error ? error.message : String(error))
      }
    })()
    return () => controller.abort()
  },
}

export const backend: SolverBackend = import.meta.env.DEV ? flaskBackend : fixtureBackend
