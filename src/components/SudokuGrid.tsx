import type { Cells } from '../api/types'
import { boxCellIndex } from '../lib/sudoku'

interface Props {
  cells: Cells
  givens: Cells
  changed?: Set<number>
  conflicts?: Set<number>
  focus?: number
}

export function SudokuGrid({ cells, givens, changed, conflicts, focus }: Props) {
  return (
    <div className="grid-frame">
      <div className="grid">
        {Array.from({ length: 9 }, (_, box) => (
          <div className="box" key={box}>
            {Array.from({ length: 9 }, (_, k) => {
              const i = boxCellIndex(box, k)
              const given = givens[i] !== 0
              const classes = ['cell']
              if (given) classes.push('is-given')
              else if (cells[i]) classes.push('is-filled')
              if (!given && changed?.has(i)) classes.push('is-changed')
              if (!given && conflicts?.has(i)) classes.push('is-conflict')
              if (focus === i) classes.push('is-focus')
              return (
                <div className={classes.join(' ')} key={i}>
                  {cells[i] || ''}
                </div>
              )
            })}
          </div>
        ))}
      </div>
    </div>
  )
}
