(function (root) {
  const STORAGE_KEY = 'sudokuTheme';
  const THEMES = ['light', 'dark'];

  function loadTheme(storage = root.localStorage) {
    const theme = storage.getItem(STORAGE_KEY);
    return THEMES.includes(theme) ? theme : 'light';
  }

  function saveTheme(theme, storage = root.localStorage) {
    if (!THEMES.includes(theme)) {
      throw new TypeError('Theme must be light or dark');
    }
    storage.setItem(STORAGE_KEY, theme);
  }

  const api = {loadTheme, saveTheme};
  root.SudokuTheme = api;
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
