# Project Instructions for GitHub Copilot

## 1. Project Overview

This project is a web-based Sudoku game application developed using Python and Flask.

The application allows users to:
- Play Sudoku puzzles.
- Select different difficulty levels.
- Validate completed Sudoku boards.
- Receive hints.
- Track game completion time.
- Use dark mode.
- Store game-related information using browser localStorage where appropriate.

## 2. Technology Stack

- Backend: Python 3.11
- Web Framework: Flask
- Frontend: HTML5, CSS3, JavaScript
- Testing Framework: pytest
- Version Control: Git and GitHub

## 3. Project Structure

- `starter/app.py` - Flask application and routes.
- `starter/sudoku_logic.py` - Sudoku generation, validation, and solving logic.
- `starter/templates/` - HTML templates.
- `starter/static/` - CSS, JavaScript, and static assets.
- `starter/requirements.txt` - Python dependencies.
- `test_app.py` - Flask application tests.
- `test_sudoku_logic.py` - Sudoku logic tests.
- `pytest.ini` - Pytest configuration.
- `README.md` - Project documentation.

## 4. Coding Conventions

- Use meaningful variable and function names.
- Follow Python PEP 8 coding standards.
- Use type hints wherever appropriate.
- Write reusable and modular functions.
- Keep Flask route handlers simple.
- Separate business logic from application routes.
- Use proper error handling and input validation.
- Avoid unnecessary code duplication.
- Write clear comments for complex logic.

## 5. Sudoku Game Rules

- A Sudoku board must contain exactly 9 rows and 9 columns.
- Each row must contain numbers from 1 to 9 without repetition.
- Each column must contain numbers from 1 to 9 without repetition.
- Each 3x3 subgrid must contain numbers from 1 to 9 without repetition.
- Use 0 to represent empty cells internally.
- Validate user-submitted boards before checking solutions.
- Use a backtracking algorithm for solving Sudoku puzzles.
- Ensure generated puzzles have a unique solution.

## 6. Frontend Guidelines

- Use HTML5 for application structure.
- Use CSS3 for responsive styling.
- Use vanilla JavaScript for interactive features.
- Ensure the application works on desktop and mobile screens.
- Maintain readable colors and sufficient contrast.
- Provide accessible labels and keyboard-friendly controls.
- Support dark mode and light mode.

## 7. Testing Requirements

- Use pytest for automated testing.
- Test Flask application routes.
- Test Sudoku validation functions.
- Test puzzle-solving functionality.
- Include invalid input and edge-case tests.
- Ensure existing tests continue to pass after modifications.

## 8. What Copilot Should Avoid

- Do not introduce unnecessary frameworks or libraries.
- Do not use jQuery.
- Do not duplicate existing functionality.
- Do not remove existing features without permission.
- Do not introduce hardcoded Sudoku solutions.
- Do not bypass Sudoku validation rules.
- Do not change the existing project architecture unnecessarily.
- Do not suggest insecure or inefficient coding practices.

## 9. Copilot Response Guidelines

- Understand the existing code before suggesting changes.
- Provide solutions that match the current project structure.
- Explain important code changes.
- Prefer maintainable, readable, and reusable code.
- Follow the project's existing conventions.
- Consider application functionality and test coverage before completing changes.