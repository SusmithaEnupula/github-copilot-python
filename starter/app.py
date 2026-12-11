import random

from flask import Flask, render_template, jsonify, request
import sudoku_logic

app = Flask(__name__)

DIFFICULTY_CLUES = {
    'easy': 45,
    'medium': 35,
    'hard': 30,
}

# Keep a simple in-memory store for current puzzle and solution
CURRENT = {
    'puzzle': None,
    'solution': None,
    'hinted': [],
    'hints_used': 0,
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/new')
def new_game():
    difficulty = request.args.get('difficulty', 'medium').strip().lower()
    if difficulty not in DIFFICULTY_CLUES:
        return jsonify({'error': 'Difficulty must be easy, medium, or hard'}), 400
    clues = int(request.args.get('clues', DIFFICULTY_CLUES[difficulty]))
    puzzle, solution = sudoku_logic.generate_puzzle(clues)
    CURRENT['puzzle'] = puzzle
    CURRENT['solution'] = solution
    CURRENT['hinted'] = []
    CURRENT['hints_used'] = 0
    return jsonify({'puzzle': puzzle, 'difficulty': difficulty})

@app.route('/hint', methods=['POST'])
def give_hint():
    data = request.json
    board = data.get('board')
    puzzle = CURRENT.get('puzzle')
    solution = CURRENT.get('solution')
    if puzzle is None or solution is None:
        return jsonify({'error': 'No game in progress'}), 400

    hinted = set(CURRENT['hinted'])
    for row in range(sudoku_logic.SIZE):
        for col in range(sudoku_logic.SIZE):
            if puzzle[row][col] != sudoku_logic.EMPTY and board[row][col] != puzzle[row][col]:
                return jsonify({'error': 'Prefilled cells cannot be changed'}), 400
            if (row, col) in hinted and board[row][col] != solution[row][col]:
                return jsonify({'error': 'Hinted cells cannot be changed'}), 400

    empty_cells = [
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if puzzle[row][col] == sudoku_logic.EMPTY and board[row][col] == sudoku_logic.EMPTY
    ]
    if not empty_cells:
        return jsonify({
            'message': 'No empty cells remain',
            'hints_used': CURRENT['hints_used'],
        })

    row, col = random.choice(empty_cells)
    CURRENT['hinted'].append((row, col))
    CURRENT['hints_used'] += 1
    return jsonify({
        'row': row,
        'col': col,
        'value': solution[row][col],
        'hints_used': CURRENT['hints_used'],
    })

@app.route('/check', methods=['POST'])
def check_solution():
    data = request.json
    board = data.get('board')
    solution = CURRENT.get('solution')
    if solution is None:
        return jsonify({'error': 'No game in progress'}), 400
    puzzle = CURRENT.get('puzzle')
    hinted = set(CURRENT['hinted'])
    for i in range(sudoku_logic.SIZE):
        for j in range(sudoku_logic.SIZE):
            if puzzle[i][j] != sudoku_logic.EMPTY and board[i][j] != puzzle[i][j]:
                return jsonify({'error': 'Prefilled cells cannot be changed'}), 400
            if (i, j) in hinted and board[i][j] != solution[i][j]:
                return jsonify({'error': 'Hinted cells cannot be changed'}), 400
    incorrect = []
    for i in range(sudoku_logic.SIZE):
        for j in range(sudoku_logic.SIZE):
            if board[i][j] != sudoku_logic.EMPTY and board[i][j] != solution[i][j]:
                incorrect.append([i, j])
    invalid_moves = sudoku_logic.find_invalid_moves(board)
    completed = (
        all(
            board[i][j] != sudoku_logic.EMPTY
            for i in range(sudoku_logic.SIZE)
            for j in range(sudoku_logic.SIZE)
        )
        and not incorrect
        and not invalid_moves
    )
    return jsonify({
        'incorrect': incorrect,
        'invalid_moves': invalid_moves,
        'completed': completed,
    })

if __name__ == '__main__':
    app.run(debug=True)