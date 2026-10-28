import random
from collections.abc import Callable

base  = 3
side  = base*base
DIFFICULTY_CLUES = {
    1: 45,
    2: 36,
    3: 28,
}

def expandLine(line):
    return line[0]+line[5:9].join([line[1:5]*(base-1)]*base)+line[9:13]

def print_board(board):
    line0  = expandLine("╔═══╤═══╦═══╗")
    line1  = expandLine("║ . │ . ║ . ║")
    line2  = expandLine("╟───┼───╫───╢")
    line3  = expandLine("╠═══╪═══╬═══╣")
    line4  = expandLine("╚═══╧═══╩═══╝")

    symbol = " 1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    nums   = [ [""]+[symbol[n] for n in row] for row in board ]
    print(line0)
    for r in range(1,side+1):
        print( "".join(n+s for n,s in zip(nums[r-1],line1.split("."))) )
        print([line2,line3,line4][(r%side==0)+(r%base==0)])

def is_valid(board, row, col, num):
    # ligne
    if num in board[row]:
        return False

    # colonne
    for r in range(9):
        if board[r][col] == num:
            return False

    # bloc 3x3
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3
    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            if board[r][c] == num:
                return False

    return True


def find_empty(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return r, c
    return None


def solve(board, on_step: Callable | None = None, sample_every=1, verbose=True, stats_out=None):
    """Résout une grille Sudoku et retourne la grille remplie.
    Retourne None si la grille n'a pas de solution.
    """
    board = [row[:] for row in board]
    attempts = 0
    backtracks = 0
    depth = 0
    max_depth = 0
    last_sent = 0
    empty_count = sum(case == 0 for line in board for case in line)

    def backtrack():
        nonlocal attempts, backtracks, depth, max_depth, last_sent
        if verbose:
            print_board(board)
        empty = find_empty(board)
        if empty is None:
            return True

        row, col = empty

        for num in range(1, 10):
            attempts += 1
            if is_valid(board, row, col, num):
                board[row][col] = num
                depth += 1
                max_depth = max(max_depth, depth)
                if on_step and attempts - last_sent >= sample_every:
                    on_step(board, row * 9 + col, attempts, depth, backtracks, max_depth, empty_count)
                    last_sent = attempts
                if backtrack():
                    return True
                board[row][col] = 0
                depth -= 1
                backtracks += 1
                if on_step and attempts - last_sent >= sample_every:
                    on_step(board, row * 9 + col, attempts, depth, backtracks, max_depth, empty_count)
                    last_sent = attempts

        return False

    solved = backtrack()
    if stats_out is not None:
        stats_out.update({
            "attempts": attempts,
            "backtracks": backtracks,
            "max_depth": max_depth,
            "empty_count": empty_count,
        })
    if solved:
        return board
    return None


def count_solutions(board, limit=2):
    """Compte les solutions jusqu'à `limit`.
    Si limit=2, on sait si la grille a 1 solution ou plusieurs.
    """
    board = [row[:] for row in board]
    count = 0

    def backtrack():
        nonlocal count

        if count >= limit:
            return

        empty = find_empty(board)
        if empty is None:
            count += 1
            return

        row, col = empty

        for num in range(1, 10):
            if is_valid(board, row, col, num):
                board[row][col] = num
                backtrack()
                board[row][col] = 0

                if count >= limit:
                    return

    backtrack()
    return count


def generateRandomBoard(board=None, difficulty=2):
    """Génère une grille de Sudoku valide avec exactement 1 solution."""
    if board is None:
        board = [[0 for _ in range(9)] for _ in range(9)]

    def fill_board(grid):
        empty = find_empty(grid)
        if empty is None:
            return True

        row, col = empty
        numbers = random.sample(range(1, 10), 9)

        for num in numbers:
            if is_valid(grid, row, col, num):
                grid[row][col] = num
                if fill_board(grid):
                    return True
                grid[row][col] = 0

        return False

    if not fill_board(board):
        return None

    target_clues = DIFFICULTY_CLUES.get(difficulty, DIFFICULTY_CLUES[2])
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    clues = 81
    for row, col in cells:
        if clues <= target_clues:
            break
        if board[row][col] == 0:
            continue

        saved = board[row][col]
        board[row][col] = 0

        if count_solutions(board, limit=2) != 1:
            board[row][col] = saved
            continue

        clues -= 1

    return board


def generate_random_board_unique(difficulty=2):
    """Alias pratique pour garder la logique de génération unique."""
    return generateRandomBoard(difficulty=difficulty)


def ask_for_difficulty():
    while True:
        try:
            level = int(input("Choisissez la difficulté (1 = facile, 2 = moyen, 3 = difficile) : "))
        except ValueError:
            print("Veuillez entrer un nombre entre 1 et 3.")
            continue

        if level in DIFFICULTY_CLUES:
            return level

        print("La difficulté doit être comprise entre 1 et 3.")


if __name__ == "__main__":
    difficulty = ask_for_difficulty()
    grille = generate_random_board_unique(difficulty=difficulty)
    print(f"\nGrille générée (niveau {difficulty}) :")
    print_board(grille)
    import time
    dep = time.time()
    solved = solve(grille)
    print("\nSolution :")
    if solved is None:
        print("Aucune solution trouvée.")
    else:
        print_board(solved)
        print(time.time() - dep)
