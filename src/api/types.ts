// Contrat commun au backend Flask et au lecteur de résolutions préenregistrées.

export type SolverId = 'bruteforce' | 'genetic' | 'mrv'
export type Difficulty = 'facile' | 'moyen' | 'difficile'

/** Grille à plat : 81 cases, ligne par ligne, 0 = vide. */
export type Cells = number[]

export interface Puzzle {
  id: string
  cells: Cells
  difficulty: Difficulty
  givens: number
}

/** État transmis à chaque étape de résolution. */
export interface StepEvent {
  grid: Cells
  /** Cases modifiées depuis le dernier événement. */
  changed: number[]
  /** Case en cours d'examen (bruteforce). */
  focus?: number
  attempts: number
  elapsedMs: number
  /** 0 → 1 */
  progress: number
  /** Compteurs propres à l'algo (profondeur, génération, conflits…). */
  meta: Record<string, number>
}

export interface StatLine {
  label: string
  value: string
}

export interface SolveResult {
  solver: SolverId
  solved: boolean
  grid: Cells
  timeMs: number
  attempts: number
  complexity: string
  complexityNote: string
  details: StatLine[]
}

export interface SolveHandlers {
  onStep: (event: StepEvent) => void
  onDone: (result: SolveResult) => void
  onError?: (message: string) => void
}

export interface SolveOptions {
  /** Multiplicateur de vitesse d'affichage, n'affecte pas les stats. */
  speed: number
}

export interface SolverBackend {
  name: string
  newGrid: (difficulty: Difficulty) => Promise<Puzzle>
  /** Lance la résolution, renvoie une fonction d'annulation. */
  solve: (puzzle: Puzzle, solver: SolverId, options: SolveOptions, handlers: SolveHandlers) => () => void
}
