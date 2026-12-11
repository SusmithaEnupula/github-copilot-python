# Refactor a Sudoku Game written in Python Flask

Use this simple Sudoku game as a starting point to practice your skills with GitHub Copilot. The goal is to refactor the code to use modern technologies, while also adding new features and improving the overall user experience.

## Getting Started

Follow these instructions to get a copy of the project up and running on your local machine.

### Dependencies

```
- Modern web browser (Chrome, Firefox, Edge, etc.)
- Python 3
```

### Installation

1. Fork this repository to your GitHub account. (You can use the "Fork" button on the top right corner of the repository page.)

2. Clone your forked repository to your local machine.

3. Open a terminal window and navigate to the "github-copilot-python/starter" directory.

4. Create a Python virtual environment and activate it (optional but highly recommended).

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install required Python packages.

```bash
pip install -r requirements.txt
```

6. Run the Flask app.

```bash
python app.py
```

7. Open http://127.0.0.1:5000 in your browser.

### Running the tests

Install the project dependencies from the `starter` directory (this also
installs pytest):

```bash
pip install -r requirements.txt
```

Run the test suite from the repository root:

```bash
python -m pytest
```

You can also run it from `starter` with `python -m pytest`.
The leaderboard and theme storage tests additionally use Node.js; they are skipped if it is unavailable.

## Project Instructions

Use GitHub Copilot to refactor the code for this game to add more advanced features. The goal is to create a more modern and maintainable codebase and add additional functionality to the final product. You can use any combination of code completion and chat features, like Ask, Edit, or Agent modes.

- Errors should be handled gracefully with appropriate messages to the user.
- Implement a Sudoku board generator that creates a valid Sudoku puzzle with a unique solution.
- The timer starts with each new puzzle and stops when the board is correctly completed.
- Implement a solution checker that verifies if the user's solution is correct using event delegation.
- The difficulty selector offers Easy, Medium, and Hard puzzles with 45, 35, and 30 target starting clues, respectively.
- Dark Mode applies a high-contrast color theme and restores the saved browser preference.
- Prefilled clues are locked in the board and rejected if changed in a submitted solution.
- The Hint button fills and locks one correct empty cell and tracks hints used.
- The Check button highlights filled entries that differ from the solution without revealing correct answers.
- Entries that duplicate a value in the same row, column, or 3×3 box are highlighted with feedback.
- The Top 10 leaderboard is stored in browser localStorage and sorted by completion time, with each player's name, time, hints used, and difficulty.
- The game uses a responsive nine-column layout on desktop, tablet, and mobile, with alternating shading across its 3×3 boxes.
- UI colors should be visually appealing and accessible.
- Display congratulations only when every cell is filled correctly.
