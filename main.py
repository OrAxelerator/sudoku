board = [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 5, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0]]


def printBoard(board):
    for line in board:
        for i, col in enumerate(line):
            print(col , '\n' if i == len(line)-1 else "_", end="")



def getNumLine(board, case:int):
    if 0 <= case <= 8:
        return [ x for x in board[case]]
    else:
        print("Erreur case en dehors de 8")
        return None

def getNumCol(board, case:int):
    if 0 <= case <= 8:
        return [ board[i][case] for i, x in enumerate(board[case])]
    else:
        print("Erreur case en dehors de 8")
        return None

def getNumCase(board, case:int):
    if 0 <= case <= 8:
        case_x = case % 3
        case_y = None
        if 0 <= case <= 2:
            case_y = 0
        elif 2 < case <= 5:
            case_y = 1
        else :
            case_y = 2

        res = []
        base_y = case_y * 3
        base_x = case_x * 3

        for y in range(base_y, base_y+3):
            print("# Y : ", y)
            for x in range(base_x, base_x+3):
                print("  x",  x)
                res.append(board[y][x])

        return res
    else :
        print("ERROR case")
        return None

def isSafe(board:list[list[int]], num:int, pos):
    case = 1
    # 
    #
    #
    # si case 1 cehck :
    # [0][0-1-2--8] 
    #
    # case 2 : 
    # [1][0--8]
    #
    #
    #
    #
    #
    #
    #
    #


printBoard(board)

print()

print(getNumCol(board, 0))