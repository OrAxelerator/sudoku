import type { SolveResult } from '../api/types'
import { fmtInt, fmtTime } from '../lib/format'
import { SOLVERS } from '../lib/solvers'

interface Props {
  /** Résultats déjà triés par classement. */
  ranked: SolveResult[]
}

export function Verdict({ ranked }: Props) {
  const [first, second] = ranked
  const winner = first.solved ? first : null
  const ratio = winner && second.solved ? second.timeMs / winner.timeMs : null

  const metrics = [
    { label: 'temps', value: (r: SolveResult) => r.timeMs, show: (r: SolveResult) => fmtTime(r.timeMs) },
    { label: 'essais', value: (r: SolveResult) => r.attempts, show: (r: SolveResult) => fmtInt(r.attempts) },
  ]

  return (
    <section className="verdict">
      <header className="verdict-head">
        <h2>Verdict</h2>
        <span className="rule" />
      </header>

      <p className="verdict-line">
        {winner ? (
          <>
            <span className={`tag tag--${winner.solver}`}>{SOLVERS[winner.solver].name}</span> l'emporte
            {ratio ? <> — {ratio.toFixed(2)}× plus rapide</> : <> — l'adversaire n'a pas trouvé de solution</>}
          </>
        ) : (
          <>Aucun vainqueur : aucune grille résolue.</>
        )}
      </p>

      <div className="compare">
        {metrics.map((m) => {
          const max = Math.max(...ranked.map(m.value), 1)
          return (
            <div className="compare-row" key={m.label}>
              <span className="compare-label">{m.label}</span>
              <div className="compare-bars">
                {ranked.map((r) => (
                  <div className={`bar bar--${r.solver}`} key={r.solver}>
                    <span className="bar-name">{SOLVERS[r.solver].code}</span>
                    <span className="bar-track">
                      <span className="bar-fill" style={{ width: `${(m.value(r) / max) * 100}%` }} />
                    </span>
                    <span className="bar-value">{m.show(r)}</span>
                  </div>
                ))}
              </div>
            </div>
          )
        })}
        <div className="compare-row">
          <span className="compare-label">complexité</span>
          <div className="compare-bars">
            {ranked.map((r) => (
              <div className={`bar bar--${r.solver}`} key={r.solver}>
                <span className="bar-name">{SOLVERS[r.solver].code}</span>
                <span className="bar-text">
                  <strong>{r.complexity}</strong> <span className="muted">{r.complexityNote}</span>
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}
