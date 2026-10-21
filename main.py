board = [[5, 3, 0, 0, 7, 0, 0, 0, 0], [6, 0, 0, 1, 5, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0]]
import random



base  = 3
side  = base*base
def expandLine(line):
    return line[0]+line[5:9].join([line[1:5]*(base-1)]*base)+line[9:13]

def printBoard():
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


printBoard()

print()

print(getNumCol(board, 0))

