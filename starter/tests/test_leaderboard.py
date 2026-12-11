import shutil
import subprocess
from pathlib import Path

import pytest


NODE = shutil.which("node")
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def run_node(script):
    if NODE is None:
        pytest.skip("Node.js is required to exercise the browser leaderboard module")
    result = subprocess.run(
        [NODE, "-e", script],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_saving_sorts_scores_and_keeps_only_the_top_ten():
    run_node(
        """
        const assert = require('node:assert/strict');
        const {saveLeaderboardEntry} = require('./starter/static/leaderboard.js');
        const storage = {
          value: null,
          getItem() { return this.value; },
          setItem(key, value) { this.value = value; }
        };
        let result;
        for (let index = 0; index < 12; index++) {
          result = saveLeaderboardEntry({
            name: `Player ${index}`,
            timeSeconds: 30 - index,
            difficulty: 'medium',
            hintsUsed: index % 3
          }, storage);
        }
        assert.equal(result.length, 10);
        assert.deepEqual(result.map(entry => entry.timeSeconds),
          [19, 20, 21, 22, 23, 24, 25, 26, 27, 28]);
        assert.deepEqual(JSON.parse(storage.value), result);
        """
    )


def test_loading_empty_corrupt_and_saved_leaderboard_data():
    run_node(
        """
        const assert = require('node:assert/strict');
        const {loadLeaderboard} = require('./starter/static/leaderboard.js');
        const storage = {
          value: null,
          getItem() { return this.value; }
        };
        assert.deepEqual(loadLeaderboard(storage), []);
        storage.value = 'not json';
        assert.deepEqual(loadLeaderboard(storage), []);
        storage.value = JSON.stringify([
          {name: 'Slower', timeSeconds: 50, difficulty: 'hard', hintsUsed: 2},
          {name: 'Fastest', timeSeconds: 20, difficulty: 'easy', hintsUsed: 0},
          {name: 'Bad entry', timeSeconds: -1, difficulty: 'medium', hintsUsed: 0}
        ]);
        assert.deepEqual(loadLeaderboard(storage).map(entry => entry.name),
          ['Fastest', 'Slower']);
        """
    )
