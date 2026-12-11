import sudoku_logic


def test_create_empty_board_has_expected_dimensions_and_values():
    board = sudoku_logic.create_empty_board()

    assert len(board) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in board)
    assert all(value == sudoku_logic.EMPTY for row in board for value in row)


def test_is_safe_rejects_row_column_and_box_conflicts():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 5

    assert not sudoku_logic.is_safe(board, 0, 4, 5)
    assert not sudoku_logic.is_safe(board, 4, 0, 5)
    assert not sudoku_logic.is_safe(board, 1, 1, 5)
    assert sudoku_logic.is_safe(board, 4, 4, 5)

def test_find_move_conflicts_identifies_row_column_and_box_duplicates():
    row_board = sudoku_logic.create_empty_board()
    row_board[0][0] = row_board[0][4] = 5
    column_board = sudoku_logic.create_empty_board()
    column_board[0][0] = column_board[4][0] = 5
    box_board = sudoku_logic.create_empty_board()
    box_board[0][0] = box_board[1][1] = 5

    assert sudoku_logic.find_move_conflicts(row_board, 0, 4) == ['row']
    assert sudoku_logic.find_move_conflicts(column_board, 4, 0) == ['column']
    assert sudoku_logic.find_move_conflicts(box_board, 1, 1) == ['box']
    assert sudoku_logic.find_move_conflicts(sudoku_logic.create_empty_board(), 0, 0) == []


def test_count_solutions_stops_after_finding_multiple_solutions():
    board = sudoku_logic.create_empty_board()
    original = [row.copy() for row in board]

    assert sudoku_logic.count_solutions(board) == 2
    assert board == original


def test_generated_puzzle_has_exactly_one_solution():
    puzzle, solution = sudoku_logic.generate_puzzle(clues=35)

    assert sudoku_logic.count_solutions(puzzle) == 1
    assert all(
        value == sudoku_logic.EMPTY or value == solution[row][col]
        for row, values in enumerate(puzzle)
        for col, value in enumerate(values)
    )
