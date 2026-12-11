// Client-side rendering and interaction for the Flask-backed Sudoku
const SIZE = 9;
let puzzle = [];
let timerInterval = null;
let timerStartedAt = null;
let timerElapsedSeconds = 0;
let currentDifficulty = 'medium';
let completionRecorded = false;
let currentTheme = 'light';
let themeStorageUnavailable = false;

function applyTheme(theme) {
  currentTheme = theme;
  document.documentElement.dataset.theme = theme;
  const button = document.getElementById('theme-toggle');
  const darkModeEnabled = theme === 'dark';
  button.innerText = darkModeEnabled ? 'Switch to light mode' : 'Switch to dark mode';
  button.setAttribute('aria-pressed', String(darkModeEnabled));
}

function initializeTheme() {
  try {
    currentTheme = window.SudokuTheme.loadTheme();
  } catch (error) {
    themeStorageUnavailable = true;
    console.error('Unable to load the saved theme preference.', error);
    const message = document.getElementById('message');
    message.style.color = 'var(--error-text)';
    message.innerText = 'Saved theme preference is unavailable; using light mode.';
  }
  applyTheme(currentTheme);

  document.getElementById('theme-toggle').addEventListener('click', () => {
    const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
    applyTheme(nextTheme);
    try {
      window.SudokuTheme.saveTheme(nextTheme);
      themeStorageUnavailable = false;
    } catch (error) {
      themeStorageUnavailable = true;
      console.error('Unable to save the theme preference.', error);
      const message = document.getElementById('message');
      message.style.color = 'var(--error-text)';
      message.innerText = 'Theme changed, but could not be saved for the next visit.';
    }
  });
}

function formatTime(totalSeconds) {
  const minutes = String(Math.floor(totalSeconds / 60)).padStart(2, '0');
  const seconds = String(totalSeconds % 60).padStart(2, '0');
  return `${minutes}:${seconds}`;
}

function getElapsedSeconds() {
  if (timerStartedAt === null || timerInterval === null) return timerElapsedSeconds;
  return Math.floor((Date.now() - timerStartedAt) / 1000);
}

function updateTimerDisplay() {
  if (timerStartedAt === null) return;
  timerElapsedSeconds = getElapsedSeconds();
  document.getElementById('timer').innerText = formatTime(timerElapsedSeconds);
}

function renderLeaderboard(entries) {
  const list = document.getElementById('leaderboard-list');
  const empty = document.getElementById('leaderboard-empty');
  list.replaceChildren();
  empty.hidden = entries.length > 0;

  for (const entry of entries) {
    const item = document.createElement('li');
    const difficulty = entry.difficulty[0].toUpperCase() + entry.difficulty.slice(1);
    item.textContent = `${entry.name} — ${formatTime(entry.timeSeconds)} — ${difficulty} — ${entry.hintsUsed} hints`;
    list.appendChild(item);
  }
}

function loadAndRenderLeaderboard() {
  try {
    renderLeaderboard(window.SudokuLeaderboard.loadLeaderboard());
  } catch (error) {
    console.error('Unable to load the leaderboard from localStorage.', error);
    document.getElementById('leaderboard-empty').textContent =
      'Leaderboard data is unavailable in this browser.';
  }
}

function saveCompletedGame() {
  if (completionRecorded) return;
  completionRecorded = true;

  const name = window.prompt('Puzzle solved! Enter your name for the leaderboard:');
  if (name === null || !name.trim()) return;

  const entry = {
    name,
    timeSeconds: timerElapsedSeconds,
    difficulty: currentDifficulty,
    hintsUsed: Number(document.getElementById('hints-used').innerText) || 0
  };
  try {
    renderLeaderboard(window.SudokuLeaderboard.saveLeaderboardEntry(entry));
  } catch (error) {
    console.error('Unable to save the leaderboard entry to localStorage.', error);
    document.getElementById('message').style.color = 'var(--error-text)';
    document.getElementById('message').innerText =
      'Congratulations! Your score could not be saved in this browser.';
  }
}

function startTimer() {
  if (timerInterval !== null) clearInterval(timerInterval);
  timerElapsedSeconds = 0;
  timerStartedAt = Date.now();
  updateTimerDisplay();
  timerInterval = setInterval(updateTimerDisplay, 1000);
}

function stopTimer() {
  if (timerInterval !== null) {
    timerElapsedSeconds = Math.floor((Date.now() - timerStartedAt) / 1000);
    clearInterval(timerInterval);
    timerInterval = null;
  }
  updateTimerDisplay();
}

function baseCellClass(row, col) {
  const alternateBox = (Math.floor(row / 3) + Math.floor(col / 3)) % 2 === 0;
  return alternateBox ? 'sudoku-cell box-alt' : 'sudoku-cell';
}

function createBoardElement() {
  const boardDiv = document.getElementById('sudoku-board');
  boardDiv.innerHTML = '';
  for (let i = 0; i < SIZE; i++) {
    const rowDiv = document.createElement('div');
    rowDiv.className = 'sudoku-row';
    for (let j = 0; j < SIZE; j++) {
      const input = document.createElement('input');
      input.type = 'text';
      input.maxLength = 1;
      input.className = baseCellClass(i, j);
      input.dataset.row = i;
      input.dataset.col = j;
      input.addEventListener('input', (e) => {
        if (e.target.disabled) {
          e.target.value = e.target.dataset.lockedValue;
          return;
        }
        const val = e.target.value.replace(/[^1-9]/g, '');
        e.target.value = val;
        updateMoveFeedback();
        if (getCurrentBoard().every(row => row.every(value => value !== 0))) {
          checkSolution();
        }
      });
      rowDiv.appendChild(input);
    }
    boardDiv.appendChild(rowDiv);
  }
}

function renderPuzzle(puz) {
  puzzle = puz;
  createBoardElement();
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = puzzle[i][j];
      const inp = inputs[idx];
      if (val !== 0) {
        inp.value = val;
        inp.disabled = true;
        inp.dataset.lockedValue = val;
        inp.className += ' prefilled';
      } else {
        inp.value = '';
        inp.disabled = false;
      }
    }
  }
}

function getMoveConflicts(inputs, cell) {
  const row = Number(cell.dataset.row);
  const col = Number(cell.dataset.col);
  const value = cell.value;
  const conflicts = new Set();
  if (!value) return conflicts;

  for (const other of inputs) {
    if (other === cell || other.value !== value) continue;

    const otherRow = Number(other.dataset.row);
    const otherCol = Number(other.dataset.col);
    if (otherRow === row) conflicts.add('row');
    if (otherCol === col) conflicts.add('column');
    if (Math.floor(otherRow / 3) === Math.floor(row / 3)
        && Math.floor(otherCol / 3) === Math.floor(col / 3)) {
      conflicts.add('3×3 box');
    }
  }
  return conflicts;
}

function updateMoveFeedback() {
  const inputs = document.getElementById('sudoku-board').getElementsByTagName('input');
  let firstInvalid = null;
  let firstConflicts = null;

  for (const input of inputs) {
    if (input.disabled) continue;
    input.classList.remove('invalid-move');
    const conflicts = getMoveConflicts(inputs, input);
    if (conflicts.size > 0) {
      input.classList.add('invalid-move');
      if (firstInvalid === null) {
        firstInvalid = input;
        firstConflicts = conflicts;
      }
    }
  }

  const message = document.getElementById('message');
  if (firstInvalid === null) {
    message.innerText = '';
    return;
  }

  message.style.color = 'var(--error-text)';
  message.innerText = `Invalid move: ${firstInvalid.value} duplicates a number in the same ${Array.from(firstConflicts).join(', ')}.`;
}

async function newGame() {
  const difficulty = document.getElementById('difficulty').value;
  const res = await fetch(`/new?difficulty=${encodeURIComponent(difficulty)}`);
  const data = await res.json();
  renderPuzzle(data.puzzle);
  currentDifficulty = data.difficulty || difficulty;
  completionRecorded = false;
  startTimer();
  document.getElementById('hints-used').innerText = '0';
  if (!themeStorageUnavailable) {
    document.getElementById('message').innerText = '';
  }
}

function getCurrentBoard() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const board = [];
  for (let i = 0; i < SIZE; i++) {
    board[i] = [];
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = inputs[idx].value;
      board[i][j] = val ? parseInt(val, 10) : 0;
    }
  }
  return board;
}

async function useHint() {
  const res = await fetch('/hint', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({board: getCurrentBoard()})
  });
  const data = await res.json();
  const msg = document.getElementById('message');
  if (data.error) {
    msg.style.color = 'var(--error-text)';
    msg.innerText = data.error;
    return;
  }
  document.getElementById('hints-used').innerText = data.hints_used;
  if (data.row === undefined) {
    msg.style.color = 'var(--error-text)';
    msg.innerText = data.message;
    return;
  }

  const index = data.row * SIZE + data.col;
  const input = document.getElementById('sudoku-board').getElementsByTagName('input')[index];
  input.value = data.value;
  input.disabled = true;
  input.dataset.lockedValue = data.value;
  input.className = `${baseCellClass(data.row, data.col)} prefilled hinted`;
  updateMoveFeedback();
  if (getCurrentBoard().every(row => row.every(value => value !== 0))) {
    await checkSolution();
    return;
  }
  msg.style.color = 'var(--success-text)';
  msg.innerText = `Hint added at row ${data.row + 1}, column ${data.col + 1}.`;
}

async function checkSolution() {
  const board = getCurrentBoard();
  const inputs = document.getElementById('sudoku-board').getElementsByTagName('input');
  const res = await fetch('/check', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({board})
  });
  const data = await res.json();
  const msg = document.getElementById('message');
  if (data.error) {
    msg.style.color = 'var(--error-text)';
    msg.innerText = data.error;
    return;
  }
  const incorrect = new Set(data.incorrect.map(x => x[0]*SIZE + x[1]));
  const invalidMoves = new Set(data.invalid_moves.map(x => x[0]*SIZE + x[1]));
  for (let idx = 0; idx < inputs.length; idx++) {
    const inp = inputs[idx];
    if (inp.disabled) continue;
    inp.className = baseCellClass(Math.floor(idx / SIZE), idx % SIZE);
    if (invalidMoves.has(idx)) {
      inp.classList.add('invalid-move');
    } else if (incorrect.has(idx)) {
      inp.classList.add('incorrect');
    }
  }
  if (data.completed) {
    stopTimer();
    msg.style.color = 'var(--success-text)';
    msg.innerText = 'Congratulations! You solved it!';
    saveCompletedGame();
  } else if (invalidMoves.size > 0) {
    msg.style.color = 'var(--error-text)';
    msg.innerText = 'Some entries violate Sudoku rules. Check the highlighted cells for duplicates.';
  } else if (Array.from(inputs).some(input => !input.value)) {
    msg.style.color = 'var(--error-text)';
    msg.innerText = 'Puzzle incomplete. Fill in all empty cells to finish.';
  } else {
    msg.style.color = 'var(--error-text)';
    msg.innerText = 'Some cells are incorrect.';
  }
}

// Wire buttons
initializeTheme();

window.addEventListener('load', () => {
  loadAndRenderLeaderboard();
  document.getElementById('new-game').addEventListener('click', newGame);
  document.getElementById('hint-button').addEventListener('click', useHint);
  document.getElementById('check-solution').addEventListener('click', checkSolution);
  // initialize
  newGame();
});