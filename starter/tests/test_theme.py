import shutil
import subprocess
from pathlib import Path

import pytest


NODE = shutil.which("node")
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def run_node(script):
    if NODE is None:
        pytest.skip("Node.js is required to exercise the browser theme module")
    result = subprocess.run(
        [NODE, "-e", script],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_theme_preference_defaults_to_light_and_restores_saved_theme():
    run_node(
        """
        const assert = require('node:assert/strict');
        const {loadTheme, saveTheme} = require('./starter/static/theme.js');
        const storage = {
          value: null,
          getItem() { return this.value; },
          setItem(key, value) { this.value = value; }
        };
        assert.equal(loadTheme(storage), 'light');
        saveTheme('dark', storage);
        assert.equal(loadTheme(storage), 'dark');
        saveTheme('light', storage);
        assert.equal(loadTheme(storage), 'light');
        storage.value = 'sepia';
        assert.equal(loadTheme(storage), 'light');
        """
    )


def test_theme_storage_rejects_unknown_theme_values():
    run_node(
        """
        const assert = require('node:assert/strict');
        const {saveTheme} = require('./starter/static/theme.js');
        assert.throws(() => saveTheme('sepia', {
          setItem() {}
        }), {name: 'TypeError'});
        """
    )
