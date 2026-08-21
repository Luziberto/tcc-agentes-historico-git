import subprocess
import tempfile
import unittest
from pathlib import Path

from tcc_pilot.domain import OracleCase, ProjectPaths
from tcc_pilot.workspace import create_toy_upstream, materialize_workspace


class WorkspaceTests(unittest.TestCase):
    def test_snapshot_and_history_do_not_leak_fixed_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = ProjectPaths(root)
            commits = create_toy_upstream(paths)
            oracle = OracleCase(
                id="toy-path-policy",
                upstream_repo=paths.upstream / "toy-path-policy",
                vulnerable_commit=commits["vulnerable"],
                fixed_commit=commits["fixed"],
            )
            snapshot = root / "snapshot"
            history = root / "history"
            materialize_workspace(oracle, "snapshot", snapshot)
            materialize_workspace(oracle, "history", history)
            self.assertFalse((snapshot / ".git").exists())
            self.assertTrue((history / ".git").is_dir())
            head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=history, text=True).strip()
            self.assertEqual(head, commits["vulnerable"])
            leaked = subprocess.run(
                ["git", "cat-file", "-e", f"{commits['fixed']}^{{commit}}"],
                cwd=history,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            self.assertNotEqual(leaked.returncode, 0)
