import copy

import pytest

import app
import sudoku_logic


@pytest.fixture
def client():
    app.app.config.update(TESTING=True)
    app.CURRENT.update(puzzle=None, solution=None, hinted=[], hints_used=0)
    with app.app.test_client() as test_client:
        yield test_client
    app.CURRENT.update(puzzle=None, solution=None, hinted=[], hints_used=0)


def test_index_renders_game_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Sudoku Game" in response.data
    assert b'name="viewport"' in response.data
    assert b'id="sudoku-board"' in response.data
    assert b'id="difficulty"' in response.data
    assert b'id="timer" role="timer"' in response.data
    assert b'id="leaderboard-list"' in response.data
    assert b'id="theme-toggle"' in response.data


@pytest.mark.parametrize(
    ("difficulty", "expected_clues"),
    [("easy", 45), ("medium", 35), ("hard", 30)],
)
def test_new_game_generates_unique_puzzle_for_each_difficulty(
    client, difficulty, expected_clues
):
    response = client.get(f"/new?difficulty={difficulty}")

    assert response.status_code == 200
    puzzle = response.get_json()["puzzle"]
    solution = app.CURRENT["solution"]

    assert response.get_json()["difficulty"] == difficulty
    assert len(puzzle) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in puzzle)
    assert (
        sum(value != sudoku_logic.EMPTY for row in puzzle for value in row)
        == expected_clues
    )
    assert all(
        value == sudoku_logic.EMPTY or value == solution[row][col]
        for row, values in enumerate(puzzle)
        for col, value in enumerate(values)
    )
    assert all(sorted(row) == list(range(1, sudoku_logic.SIZE + 1)) for row in solution)
    assert all(
        sorted(solution[row][col] for row in range(sudoku_logic.SIZE))
        == list(range(1, sudoku_logic.SIZE + 1))
        for col in range(sudoku_logic.SIZE)
    )
    assert all(
        sorted(
            solution[row + row_offset][col + col_offset]
            for row_offset in range(3)
            for col_offset in range(3)
        )
        == list(range(1, sudoku_logic.SIZE + 1))
        for row in range(0, sudoku_logic.SIZE, 3)
        for col in range(0, sudoku_logic.SIZE, 3)
    )
    assert sudoku_logic.count_solutions(puzzle) == 1


def test_new_game_preserves_custom_clue_count(client):
    response = client.get("/new?clues=40")

    assert response.status_code == 200
    puzzle = response.get_json()["puzzle"]
    assert sum(value != sudoku_logic.EMPTY for row in puzzle for value in row) == 40
    assert sudoku_logic.count_solutions(puzzle) == 1


def test_new_game_rejects_unknown_difficulty(client):
    response = client.get("/new?difficulty=expert")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Difficulty must be easy, medium, or hard"
    }


def test_check_without_game_returns_error(client):
    response = client.post("/check", json={"board": sudoku_logic.create_empty_board()})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_check_correct_solution_returns_no_incorrect_cells(client):
    client.get("/new")

    response = client.post("/check", json={"board": app.CURRENT["solution"]})

    assert response.status_code == 200
    assert response.get_json() == {
        "incorrect": [],
        "invalid_moves": [],
        "completed": True,
    }
    assert "solution" not in response.get_json()


def test_check_incomplete_board_is_not_completed(client):
    client.get("/new?clues=45")
    board = copy.deepcopy(app.CURRENT["puzzle"])
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if board[row][col] == sudoku_logic.EMPTY
    )
    board[row][col] = app.CURRENT["solution"][row][col] % sudoku_logic.SIZE + 1

    response = client.post("/check", json={"board": board})
    result = response.get_json()

    assert response.status_code == 200
    assert result["completed"] is False
    assert result["incorrect"] == [[row, col]]
    assert "solution" not in result


def test_check_incorrect_complete_board_is_not_completed(client):
    client.get("/new?clues=45")
    board = copy.deepcopy(app.CURRENT["solution"])
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if app.CURRENT["puzzle"][row][col] == sudoku_logic.EMPTY
    )
    board[row][col] = board[row][col] % sudoku_logic.SIZE + 1

    response = client.post("/check", json={"board": board})
    result = response.get_json()

    assert response.status_code == 200
    assert result["completed"] is False
    assert [row, col] in result["incorrect"]


def test_check_reports_each_incorrect_cell(client):
    client.get("/new")
    board = copy.deepcopy(app.CURRENT["solution"])
    puzzle = app.CURRENT["puzzle"]
    editable_cells = [
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] == sudoku_logic.EMPTY
    ]
    (first_row, first_col), (second_row, second_col) = editable_cells[:2]
    board[first_row][first_col] = board[first_row][first_col] % sudoku_logic.SIZE + 1
    board[second_row][second_col] = board[second_row][second_col] % sudoku_logic.SIZE + 1

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert response.get_json()["incorrect"] == [
        [first_row, first_col],
        [second_row, second_col],
    ]
    assert response.get_json()["completed"] is False
    assert "solution" not in response.get_json()


def test_check_reports_invalid_duplicate_moves(client):
    client.get("/new?clues=45")
    puzzle = app.CURRENT["puzzle"]
    solution = app.CURRENT["solution"]
    board = copy.deepcopy(solution)
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] == sudoku_logic.EMPTY
    )
    peer_col = next(
        other_col
        for other_col in range(sudoku_logic.SIZE)
        if other_col != col and solution[row][other_col] != solution[row][col]
    )
    board[row][col] = solution[row][peer_col]

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert [row, col] in response.get_json()["invalid_moves"]


def test_check_accepts_valid_editable_move(client):
    client.get("/new?clues=45")
    puzzle = app.CURRENT["puzzle"]
    solution = app.CURRENT["solution"]
    board = copy.deepcopy(puzzle)
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] == sudoku_logic.EMPTY
    )
    board[row][col] = solution[row][col]

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert response.get_json()["invalid_moves"] == []
    assert [row, col] not in response.get_json()["incorrect"]


def test_check_rejects_changes_to_prefilled_cells(client):
    client.get("/new?clues=45")
    puzzle = copy.deepcopy(app.CURRENT["puzzle"])
    board = copy.deepcopy(puzzle)
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] != sudoku_logic.EMPTY
    )
    board[row][col] = sudoku_logic.EMPTY

    response = client.post("/check", json={"board": board})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Prefilled cells cannot be changed"}
    assert app.CURRENT["puzzle"] == puzzle


def test_hint_fills_and_locks_an_empty_cell(client):
    client.get("/new?clues=45")
    puzzle = copy.deepcopy(app.CURRENT["puzzle"])

    response = client.post("/hint", json={"board": copy.deepcopy(puzzle)})
    result = response.get_json()
    row, col = result["row"], result["col"]

    assert response.status_code == 200
    assert puzzle[row][col] == sudoku_logic.EMPTY
    assert result["value"] == app.CURRENT["solution"][row][col]
    assert result["hints_used"] == 1
    assert app.CURRENT["hinted"] == [(row, col)]

    changed_board = copy.deepcopy(puzzle)
    changed_board[row][col] = sudoku_logic.EMPTY
    locked_response = client.post("/check", json={"board": changed_board})

    assert locked_response.status_code == 400
    assert locked_response.get_json() == {"error": "Hinted cells cannot be changed"}


def test_hint_count_increments_and_hints_distinct_empty_cells(client):
    client.get("/new?clues=45")
    board = copy.deepcopy(app.CURRENT["puzzle"])

    first = client.post("/hint", json={"board": board}).get_json()
    board[first["row"]][first["col"]] = first["value"]
    second = client.post("/hint", json={"board": board}).get_json()

    assert first["hints_used"] == 1
    assert second["hints_used"] == 2
    assert (first["row"], first["col"]) != (second["row"], second["col"])


def test_hint_reports_when_no_empty_cells_remain(client):
    client.get("/new")

    response = client.post("/hint", json={"board": copy.deepcopy(app.CURRENT["solution"])})

    assert response.status_code == 200
    assert response.get_json() == {
        "message": "No empty cells remain",
        "hints_used": 0,
    }


def test_hint_count_resets_for_new_game(client):
    client.get("/new?clues=45")
    client.post("/hint", json={"board": copy.deepcopy(app.CURRENT["puzzle"])})

    client.get("/new?clues=45")

    assert app.CURRENT["hints_used"] == 0
    assert app.CURRENT["hinted"] == []


def test_check_accepts_and_checks_editable_cells(client):
    client.get("/new?clues=45")
    puzzle = app.CURRENT["puzzle"]
    solution = app.CURRENT["solution"]
    board = copy.deepcopy(puzzle)
    row, col = next(
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] == sudoku_logic.EMPTY
    )
    board[row][col] = solution[row][col]

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert [row, col] not in response.get_json()["incorrect"]
