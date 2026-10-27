import type { Puzzle, SolveResult, SolverId, StepEvent } from '../api/types'
import { fmtInt, fmtTime } from '../lib/format'
import { SOLVERS } from '../lib/solvers'
import { findConflicts } from '../lib/sudoku'
import { SudokuGrid } from './SudokuGrid'

export type RunStatus = 'idle' | 'running' | 'done' | 'error'

export interface RunState {
  status: RunStatus
  step?: StepEvent
  result?: SolveResult
  error?: string
}

interface Props {
  solver: SolverId
  puzzle: Puzzle | null
  run: RunState
  rank?: number
}

const SEGMENTS = 32

export function SolverPanel({ solver, puzzle, run, rank }: Props) {
  const info = SOLVERS[solver]
  const empty = Array<number>(81).fill(0)
  const givens = puzzle?.cells ?? empty
  const cells = run.result?.grid ?? run.step?.grid ?? givens
  const conflicts = run.status === 'idle' ? undefined : findConflicts(cells)
  const progress = run.status === 'done' && run.result?.solved ? 1 : (run.step?.progress ?? 0)
  const filled = Math.round(progress * SEGMENTS)

  return (
    <section className={`panel panel--${solver}`}>
      <header className="panel-head">
        <span className="panel-code">{info.code}</span>
        <div className="panel-title">
          <h2>{info.name}</h2>
          <span className="muted">{info.tagline}</span>
        </div>
        <PanelBadge run={run} rank={rank} />
      </header>

      <dl className="ticker">
        <div>
          <dt>temps</dt>
          <dd>{fmtTime(run.step?.elapsedMs ?? 0)}</dd>
        </div>
        <div>
          <dt>essais</dt>
          <dd>{fmtInt(run.step?.attempts ?? 0)}</dd>
        </div>
        {info.live.map(({ key, label }) => (
          <div key={key}>
            <dt>{label}</dt>
            <dd>{fmtInt(run.step?.meta[key] ?? 0)}</dd>
          </div>
        ))}
      </dl>

      <SudokuGrid
        cells={cells}
        givens={givens}
        changed={run.status === 'running' ? new Set(run.step?.changed) : undefined}
        conflicts={conflicts}
        focus={run.status === 'running' ? run.step?.focus : undefined}
      />

      <div className="progress" aria-label={`progression ${Math.round(progress * 100)} %`}>
        <div className="progress-track">
          {Array.from({ length: SEGMENTS }, (_, i) => (
            <span key={i} className={i < filled ? 'on' : ''} />
          ))}
        </div>
        <span className="progress-pct">{String(Math.round(progress * 100)).padStart(3, ' ')}%</span>
      </div>

      <div className="results">
        {run.status === 'idle' && <p className="hint">// lance le défi pour afficher les stats</p>}
        {run.status === 'running' && (
          <p className="hint">
            // résolution en cours<span className="caret" />
          </p>
        )}
        {run.status === 'error' && <p className="hint hint--bad">// erreur : {run.error}</p>}
        {run.status === 'done' && run.result && <StatsTable result={run.result} />}
      </div>
    </section>
  )
}

function PanelBadge({ run, rank }: { run: RunState; rank?: number }) {
  if (run.status === 'running') return <span className="badge">EN COURS</span>
  if (run.status !== 'done' || !run.result) return <span className="badge badge--ghost">PRÊT</span>
  if (!run.result.solved) return <span className="badge badge--bad">ÉCHEC</span>
  if (rank === 1) return <span className="badge badge--win">#1 VAINQUEUR</span>
  if (rank) return <span className="badge badge--ghost">#{rank}</span>
  return <span className="badge badge--win">RÉSOLU</span>
}

function StatsTable({ result }: { result: SolveResult }) {
  return (
    <table className="stats">
      <caption>// rapport d'exécution</caption>
      <tbody>
        <tr>
          <th>statut</th>
          <td className={result.solved ? 'good' : 'bad'}>{result.solved ? 'résolu' : 'non résolu (minimum local)'}</td>
        </tr>
        <tr>
          <th>temps</th>
          <td>{fmtTime(result.timeMs)}</td>
        </tr>
        <tr>
          <th>essais</th>
          <td>{fmtInt(result.attempts)}</td>
        </tr>
        <tr>
          <th>complexité</th>
          <td>
            <strong>{result.complexity}</strong> <span className="muted">{result.complexityNote}</span>
          </td>
        </tr>
        {result.details.map((d) => (
          <tr key={d.label}>
            <th>{d.label}</th>
            <td>{d.value}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
