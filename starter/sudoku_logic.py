import copy
import random

SIZE = 9
EMPTY = 0

def deep_copy(board):
    return copy.deepcopy(board)

def create_empty_board():
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]

def is_safe(board, row, col, num):
    # Check row and column
    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False
    # Check 3x3 box
    start_row = row - row % 3
    start_col = col - col % 3
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    return True

def find_move_conflicts(board, row, col):
    value = board[row][col]
    if value == EMPTY:
        return []

    conflicts = []
    if any(board[row][other_col] == value for other_col in range(SIZE) if other_col != col):
        conflicts.append('row')
    if any(board[other_row][col] == value for other_row in range(SIZE) if other_row != row):
        conflicts.append('column')
    start_row = row - row % 3
    start_col = col - col % 3
    if any(
        board[other_row][other_col] == value
        for other_row in range(start_row, start_row + 3)
        for other_col in range(start_col, start_col + 3)
        if (other_row, other_col) != (row, col)
    ):
        conflicts.append('box')
    return conflicts

def find_invalid_moves(board):
    return [
        [row, col]
        for row in range(SIZE)
        for col in range(SIZE)
        if board[row][col] != EMPTY and find_move_conflicts(board, row, col)
    ]

def count_solutions(board, limit=2):
    full_mask = (1 << SIZE) - 1
    row_masks = [0] * SIZE
    col_masks = [0] * SIZE
    box_masks = [0] * SIZE

    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if value == EMPTY:
                continue
            if value < 1 or value > SIZE:
                return 0

            bit = 1 << (value - 1)
            box = (row // 3) * 3 + col // 3
            if row_masks[row] & bit or col_masks[col] & bit or box_masks[box] & bit:
                return 0
            row_masks[row] |= bit
            col_masks[col] |= bit
            box_masks[box] |= bit

    def search():
        if limit <= 0:
            return 0

        best_cell = None
        best_candidates = 0
        best_count = SIZE + 1
        for row in range(SIZE):
            for col in range(SIZE):
                if board[row][col] != EMPTY:
                    continue
                box = (row // 3) * 3 + col // 3
                candidates = full_mask & ~(
                    row_masks[row] | col_masks[col] | box_masks[box]
                )
                candidate_count = candidates.bit_count()
                if candidate_count == 0:
                    return 0
                if candidate_count < best_count:
                    best_cell = (row, col, box)
                    best_candidates = candidates
                    best_count = candidate_count
                    if best_count == 1:
                        break
            if best_count == 1:
                break

        if best_cell is None:
            return 1

        row, col, box = best_cell
        solutions = 0
        while best_candidates:
            bit = best_candidates & -best_candidates
            best_candidates ^= bit
            value = bit.bit_length()

            board[row][col] = value
            row_masks[row] |= bit
            col_masks[col] |= bit
            box_masks[box] |= bit

            solutions += search()

            board[row][col] = EMPTY
            row_masks[row] ^= bit
            col_masks[col] ^= bit
            box_masks[box] ^= bit

            if solutions >= limit:
                break
        return solutions

    return search()

def fill_board(board):
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                possible = list(range(1, SIZE + 1))
                random.shuffle(possible)
                for candidate in possible:
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True

def remove_cells(board, clues):
    cells = [(row, col) for row in range(SIZE) for col in range(SIZE)]
    random.shuffle(cells)
    remaining = SIZE * SIZE

    for row, col in cells:
        if remaining <= clues:
            break
        value = board[row][col]
        board[row][col] = EMPTY
        if count_solutions(board) == 1:
            remaining -= 1
        else:
            board[row][col] = value

def generate_puzzle(clues=35):
    board = create_empty_board()
    fill_board(board)
    solution = deep_copy(board)
    remove_cells(board, clues)
    puzzle = deep_copy(board)
    return puzzle, solution
