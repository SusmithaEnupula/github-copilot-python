(function (root) {
  const STORAGE_KEY = 'sudokuLeaderboard';
  const MAX_ENTRIES = 10;
  const DIFFICULTIES = ['easy', 'medium', 'hard'];

  function isValidEntry(entry) {
    return entry !== null
      && typeof entry === 'object'
      && typeof entry.name === 'string'
      && entry.name.trim().length > 0
      && Number.isInteger(entry.timeSeconds)
      && entry.timeSeconds >= 0
      && DIFFICULTIES.includes(entry.difficulty)
      && Number.isInteger(entry.hintsUsed)
      && entry.hintsUsed >= 0;
  }

  function loadLeaderboard(storage = root.localStorage) {
    const stored = storage.getItem(STORAGE_KEY);
    if (stored === null || stored === '') return [];

    let entries;
    try {
      entries = JSON.parse(stored);
    } catch (error) {
      return [];
    }

    if (!Array.isArray(entries)) return [];
    return entries
      .filter(isValidEntry)
      .map(entry => ({
        name: entry.name.trim(),
        timeSeconds: entry.timeSeconds,
        difficulty: entry.difficulty,
        hintsUsed: entry.hintsUsed
      }))
      .sort((left, right) => left.timeSeconds - right.timeSeconds)
      .slice(0, MAX_ENTRIES);
  }

  function saveLeaderboardEntry(entry, storage = root.localStorage) {
    if (!isValidEntry(entry)) {
      throw new TypeError('Invalid leaderboard entry');
    }

    const entries = loadLeaderboard(storage);
    entries.push({
      name: entry.name.trim(),
      timeSeconds: entry.timeSeconds,
      difficulty: entry.difficulty,
      hintsUsed: entry.hintsUsed
    });
    entries.sort((left, right) => left.timeSeconds - right.timeSeconds);
    const topEntries = entries.slice(0, MAX_ENTRIES);
    storage.setItem(STORAGE_KEY, JSON.stringify(topEntries));
    return topEntries;
  }

  const api = {loadLeaderboard, saveLeaderboardEntry};
  root.SudokuLeaderboard = api;
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
