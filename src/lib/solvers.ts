import type { SolverId } from '../api/types'

export interface SolverInfo {
  id: SolverId
  code: string
  name: string
  tagline: string
  /** Compteurs live affichés au-dessus de la grille (clés de StepEvent.meta). */
  live: { key: string; label: string }[]
}

export const SOLVERS: Record<SolverId, SolverInfo> = {
  bruteforce: {
    id: 'bruteforce',
    code: 'A',
    name: 'Bruteforce',
    tagline: 'backtracking · DFS',
    live: [
      { key: 'depth', label: 'prof.' },
      { key: 'backtracks', label: 'retours' },
    ],
  },
  genetic: {
    id: 'genetic',
    code: 'B',
    name: 'Génétique',
    tagline: 'sélection · croisement · mutation',
    live: [
      { key: 'generation', label: 'gén.' },
      { key: 'conflicts', label: 'conflits' },
    ],
  },
}

export const SOLVER_IDS: SolverId[] = ['bruteforce', 'genetic']
