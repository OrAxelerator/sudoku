import { useEffect, useEffectEvent, useRef, useState, type ReactNode } from 'react'
import { backend } from './api/client'
import type { Difficulty, Puzzle, SolveResult, SolverId } from './api/types'
import { SolverPanel, type RunState } from './components/SolverPanel'
import { Verdict } from './components/Verdict'
import { SOLVER_IDS, SOLVERS } from './lib/solvers'
import './App.css'

type Mode = 'solo' | 'duel'

const DIFFICULTIES: Difficulty[] = ['facile', 'moyen', 'difficile']
const SPEEDS = [1, 2, 5]
const OHARA_GRID = [
  0, 0, 3, 0, 0, 5, 0, 4, 6,
  0, 8, 0, 0, 1, 0, 5, 2, 0,
  0, 5, 0, 0, 6, 9, 0, 0, 0,
  0, 0, 0, 5, 0, 0, 2, 0, 0,
  5, 3, 0, 0, 0, 0, 0, 9, 7,
  7, 0, 8, 0, 0, 0, 0, 0, 0,
  0, 0, 5, 0, 0, 0, 0, 3, 0,
  0, 0, 0, 0, 9, 3, 7, 0, 2,
  0, 0, 4, 7, 0, 2, 0, 0, 0,
]
const IDLE: Record<SolverId, RunState> = {
  bruteforce: { status: 'idle' }, genetic: { status: 'idle' }, mrv: { status: 'idle' },
}

function rankResults(results: SolveResult[]): SolveResult[] {
  return [...results].sort((a, b) => Number(b.solved) - Number(a.solved) || a.timeMs - b.timeMs)
}

export default function App() {
  const [mode, setMode] = useState<Mode>('duel')
  const [soloSolver, setSoloSolver] = useState<SolverId>('bruteforce')
  const [duelSolvers, setDuelSolvers] = useState<[SolverId, SolverId]>(['bruteforce', 'genetic'])
  const [difficulty, setDifficulty] = useState<Difficulty>('moyen')
  const [speed, setSpeed] = useState(1)
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null)
  const [loading, setLoading] = useState(true)
  const [apiError, setApiError] = useState<string | null>(null)
  const [showDemoNotice, setShowDemoNotice] = useState(true)
  const [runs, setRuns] = useState(IDLE)
  const cancels = useRef<(() => void)[]>([])

  const active: SolverId[] = mode === 'duel' ? duelSolvers : [soloSolver]
  const running = active.some((s) => runs[s].status === 'running')
  const results = active.flatMap((s) => (runs[s].result ? [runs[s].result] : []))
  const allDone = results.length === active.length
  const ranked = allDone ? rankResults(results) : []
  const rankOf = (s: SolverId) => (mode === 'duel' && allDone ? ranked.findIndex((r) => r.solver === s) + 1 : undefined)
  const status = loading ? 'génération' : running ? 'en cours' : allDone ? 'terminé' : 'prêt'

  function stopAll() {
    cancels.current.forEach((cancel) => cancel())
    cancels.current = []
  }

  async function newGrid(d = difficulty) {
    stopAll()
    setLoading(true)
    setApiError(null)
    setRuns(IDLE)
    try {
      setPuzzle(await backend.newGrid(d))
    } catch (error) {
      setApiError(error instanceof Error ? error.message : String(error))
    } finally {
      setLoading(false)
    }
  }

  function loadOharaGrid() {
    stopAll()
    setLoading(true)
    setApiError(null)
    setRuns(IDLE)
    setPuzzle({
      id: 'ohara',
      cells: [...OHARA_GRID],
      difficulty: 'difficile',
      givens: OHARA_GRID.filter((value) => value !== 0).length,
    })
    setLoading(false)
  }

  function launch() {
    if (!puzzle || loading) return
    stopAll()
    setRuns(IDLE)
    for (const solver of active) {
      const patch = (next: Partial<RunState>) => setRuns((r) => ({ ...r, [solver]: { ...r[solver], ...next } }))
      patch({ status: 'running' })
      cancels.current.push(
        backend.solve(puzzle, solver, { speed }, {
          onStep: (step) => patch({ step }),
          onDone: (result) => patch({ status: 'done', result }),
          onError: (error) => patch({ status: 'error', error }),
        }),
      )
    }
  }

  function abort() {
    stopAll()
    setRuns(IDLE)
  }

  const onKey = useEffectEvent((e: KeyboardEvent) => {
    if (e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement) return
    if (e.code === 'Space') {
      e.preventDefault()
      if (running) abort()
      else launch()
    } else if (e.key.toLowerCase() === 'n' && !running) {
      newGrid()
    }
  })

  useEffect(() => {
    let alive = true
    backend.newGrid('moyen').then((p) => {
      if (!alive) return
      setPuzzle(p)
      setLoading(false)
    }).catch((error: unknown) => {
      if (!alive) return
      setApiError(error instanceof Error ? error.message : String(error))
      setLoading(false)
    })
    window.addEventListener('keydown', onKey)
    return () => {
      alive = false
      window.removeEventListener('keydown', onKey)
      cancels.current.forEach((cancel) => cancel())
    }
  }, [])

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark" aria-hidden>
            {Array.from({ length: 9 }, (_, i) => (
              <i key={i} />
            ))}
          </span>
          <h1>
            sudoku<span className="muted">/</span>arena
          </h1>
        </div>
        <div className="topbar-meta">
          <span>
            backend <b>{backend.name}</b>
          </span>
          <span>
            grille <b>{puzzle ? puzzle.id.slice(0, 8) : '--------'}</b>
          </span>
          <span className={`status status--${running ? 'run' : allDone ? 'done' : 'idle'}`}>
            <i /> {status}
          </span>
        </div>
      </header>

      <div className="controls">
        <Field label="mode">
          <Segmented
            value={mode}
            options={[
              { value: 'solo', label: 'Solo' },
              { value: 'duel', label: 'Duel' },
            ]}
            onChange={(m) => {
              abort()
              setMode(m)
            }}
            disabled={running}
          />
        </Field>

        {mode === 'solo' && (
          <Field label="algo">
            <Segmented
              value={soloSolver}
              options={SOLVER_IDS.map((s) => ({ value: s, label: SOLVERS[s].name }))}
              onChange={(s) => {
                abort()
                setSoloSolver(s)
              }}
              disabled={running}
            />
          </Field>
        )}

        {mode === 'duel' && duelSolvers.map((solver, index) => (
          <Field key={index} label={`algo ${index + 1}`}>
            <select
              className="control-select"
              value={solver}
              onChange={(event) => {
                const selected = event.target.value as SolverId
                const next = [...duelSolvers] as [SolverId, SolverId]
                const otherIndex = index === 0 ? 1 : 0
                if (selected === next[otherIndex]) next[otherIndex] = next[index]
                next[index] = selected
                abort()
                setDuelSolvers(next)
              }}
              disabled={running}
            >
              {SOLVER_IDS.map((id) => <option key={id} value={id}>{SOLVERS[id].name}</option>)}
            </select>
          </Field>
        ))}

        <Field label="difficulté / grille">
          <select
            className="control-select"
            value={puzzle?.id === 'ohara' ? 'ohara' : difficulty}
            onChange={(event) => {
              if (event.target.value === 'ohara') {
                loadOharaGrid()
              } else {
                const d = event.target.value as Difficulty
                setDifficulty(d)
                void newGrid(d)
              }
            }}
            disabled={running || loading}
          >
            {DIFFICULTIES.map((d) => <option key={d} value={d}>{d}</option>)}
            <option value="ohara">Ohara</option>
          </select>
        </Field>

        <Field label="vitesse">
          <select
            className="control-select"
            value={speed}
            onChange={(event) => setSpeed(Number(event.target.value))}
            disabled={running}
          >
            {SPEEDS.map((s) => <option key={s} value={s}>×{s}</option>)}
          </select>
        </Field>

        <div className="actions">
          <button className="btn" onClick={() => void newGrid()} disabled={running || loading}>
            ↻ nouvelle grille <kbd>N</kbd>
          </button>
          {running ? (
            <button className="btn btn--stop" onClick={abort}>
              ■ arrêter <kbd>espace</kbd>
            </button>
          ) : (
            <button className="btn btn--primary" onClick={launch} disabled={!puzzle || loading}>
              ▶ lancer le défi <kbd>espace</kbd>
            </button>
          )}
        </div>
      </div>

      <div className="puzzle-info">
        <span>
          <b>{puzzle?.givens ?? '--'}</b> indices
        </span>
        <span>
          <b>{puzzle ? 81 - puzzle.givens : '--'}</b> cases à trouver
        </span>
        <span>
          niveau <b>{puzzle?.difficulty ?? '--'}</b>
        </span>
      </div>

      {apiError && <p className="api-error">{apiError} — démarre Flask avec <code>python -m backend.app</code>.</p>}

      <main className={`arena arena--${mode}`}>
        {active.map((s) => (
          <SolverPanel key={s} solver={s} puzzle={puzzle} run={runs[s]} rank={rankOf(s)} />
        ))}
      </main>

      {mode === 'duel' && allDone && <Verdict ranked={ranked} />}

      {showDemoNotice && (
        <div className="notice-backdrop" role="presentation">
          <section className="notice-dialog" role="dialog" aria-modal="true" aria-labelledby="notice-title">
            <span className="notice-kicker">sudoku/arena · information</span>
            <h2 id="notice-title">À propos de cette démo</h2>
            <p>
              Sur GitHub Pages, aucun algorithme Python n’est exécuté : le site rejoue quelques résolutions
              préenregistrées pour montrer l’interface.
            </p>
            <p>
              Pour lancer les algorithmes sur ton ordinateur, clone le dépôt puis suis les instructions du README.
            </p>
            {import.meta.env.DEV && (
              <p className="notice-dev">
                Cette fenêtre reste affichée en développement pour le débogage. Ici, le site utilise Flask en direct
                si le serveur local est lancé.
              </p>
            )}
            <button className="btn btn--primary notice-close" onClick={() => setShowDemoNotice(false)}>
              J’ai compris
            </button>
          </section>
        </div>
      )}

      <footer className="footer">
        <span>espace : lancer / arrêter</span>
        <span>N : nouvelle grille</span>
        <span className="muted">
          {backend.name === 'démo préenregistrée'
            ? 'résolutions enregistrées · temps issus des calculs sauvegardés'
            : 'temps de calcul mesuré · animation ralentie pour visualiser les étapes'}
        </span>
      </footer>
    </div>
  )
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="field">
      <span className="field-label">{label}</span>
      {children}
    </div>
  )
}

interface SegmentedProps<T> {
  value: T
  options: { value: T; label: string }[]
  onChange: (value: T) => void
  disabled?: boolean
}

function Segmented<T extends string | number>({ value, options, onChange, disabled }: SegmentedProps<T>) {
  return (
    <div className="segmented" role="radiogroup">
      {options.map((o) => (
        <button
          key={o.value}
          role="radio"
          aria-checked={o.value === value}
          className={o.value === value ? 'is-active' : ''}
          onClick={() => onChange(o.value)}
          disabled={disabled}
        >
          {o.label}
        </button>
      ))}
    </div>
  )
}
