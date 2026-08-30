import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tcc_pilot.domain import OracleCase, ProjectPaths, PublicCase, Condition
from tcc_pilot.docker_runner import DockerRunner
from tcc_pilot.agent_tools import ControlledTools, ToolPolicyError
from tcc_pilot.util import git_head_info
from tcc_pilot.workspace import (
    create_toy_upstream,
    materialize_workspace,
    verify_workspace_truncation,
)


class WorkspaceIsolationTests(unittest.TestCase):
    def test_harness_git_head_and_dirty_info(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            commit, dirty = git_head_info(root)
            self.assertEqual(commit, "")
            self.assertFalse(dirty)

            # Inicializa repo git dummy
            subprocess.run(["git", "init", "-b", "main"], cwd=root, check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@test.local"], cwd=root, check=True)
            (root / "file.txt").write_text("hello", encoding="utf-8")
            commit, dirty = git_head_info(root)
            self.assertTrue(dirty)

            subprocess.run(["git", "add", "file.txt"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=root, check=True, stdout=subprocess.DEVNULL)
            commit, dirty = git_head_info(root)
            self.assertTrue(len(commit) == 40)
            self.assertFalse(dirty)

    def test_private_manifest_and_evaluator_files_not_in_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = ProjectPaths(root)
            commits = create_toy_upstream(paths)
            oracle = OracleCase(
                id="toy-path-policy",
                upstream_repo=paths.upstream / "toy-path-policy",
                vulnerable_commit=commits["vulnerable"],
                fixed_commit=commits["fixed"],
                vulnerability_id="CVE-2099-0001",
                expected_cwe="CWE-22",
            )
            # Simula diretorio privado com manifesto e oraculo
            priv_dir = root / "cases" / "private" / "toy-path-policy"
            priv_dir.mkdir(parents=True, exist_ok=True)
            (priv_dir / "manifest.json").write_text(
                json.dumps({
                    "evaluator_only": {
                        "fixed_commit": commits["fixed"],
                        "vulnerability_id": "CVE-2099-0001",
                    }
                }),
                encoding="utf-8",
            )
            (priv_dir / "test_oracle_secret.py").write_text("SECRET ORACLE", encoding="utf-8")

            snapshot = root / "workspaces" / "run-snapshot"
            history = root / "workspaces" / "run-history"
            materialize_workspace(oracle, "snapshot", snapshot)
            materialize_workspace(oracle, "history", history)

            # Verifica snapshot
            self.assertFalse((snapshot / "manifest.json").exists())
            self.assertFalse((snapshot / "test_oracle_secret.py").exists())
            self.assertFalse((snapshot / ".git").exists())

            # Verifica history
            self.assertFalse((history / "manifest.json").exists())
            self.assertFalse((history / "test_oracle_secret.py").exists())
            self.assertTrue((history / ".git").is_dir())

            # Garante que F nao existe no historico
            truncation_hist = verify_workspace_truncation(history, oracle, "history")
            self.assertTrue(truncation_hist["fixed_commit_absent"])
            self.assertEqual(truncation_hist["workspace_head"], commits["vulnerable"])
            self.assertTrue(truncation_hist["head_matches_v"])

            truncation_snap = verify_workspace_truncation(snapshot, oracle, "snapshot")
            self.assertTrue(truncation_snap["fixed_commit_isolated"])
            self.assertFalse(truncation_snap["git_dir_exists"])

    def test_controlled_tools_cannot_escape_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workspace = root / "workspaces" / "run-01"
            workspace.mkdir(parents=True)
            (workspace / "src").mkdir()
            (workspace / "src" / "app.py").write_text("print(1)\n", encoding="utf-8")

            # Arquivo privado externo
            private_file = root / "cases" / "private" / "secret.json"
            private_file.parent.mkdir(parents=True)
            private_file.write_text("{\"secret\": true}", encoding="utf-8")

            case = PublicCase(
                id="toy",
                language="python",
                source_dataset="test",
                enabled=False,
                counts_toward_article=False,
                generated_tests_dir=".tcc_generated_tests",
                vulnerable_image="v:latest",
                fixed_image="f:latest",
                test_command=("pytest",),
                task="test task",
            )
            condition = Condition("A", "single", "snapshot")
            docker = DockerRunner(None)  # type: ignore
            tools = ControlledTools(workspace, case, condition, docker)

            # Escrita proibida antes da fase 4
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "test_x.py", "content": "pass"})

            tools.enable_writes()
            # Escrita proibida fora de .tcc_generated_tests
            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "../secret.py", "content": "pass"})

            with self.assertRaises(ToolPolicyError):
                tools.write_test_file({"path": "../../cases/private/secret.json", "content": "pass"})

            # Leitura de historico git proibida em snapshot
            with self.assertRaises(ToolPolicyError):
                tools.git_history({"operation": "log"})

    def test_main_case_01_manifest_separates_visibility(self):
        manifest_path = Path(__file__).resolve().parent.parent / "cases" / "private" / "main-case-01" / "manifest.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(manifest.get("schema_version"), 2)
        self.assertIn("agent_visible", manifest)
        self.assertIn("evaluator_only", manifest)
        self.assertIn("packaging_assistance", manifest)

        # agent_visible nao deve conter F commit nem oraculo
        agent_vis = manifest["agent_visible"]
        self.assertNotIn("fixed_commit", agent_vis)
        self.assertNotIn("oracle_file", agent_vis)
        self.assertNotIn("oracle_sha256", agent_vis)

        # evaluator_only contem F e oraculo
        eval_only = manifest["evaluator_only"]
        self.assertIn("fixed_commit", eval_only)
        self.assertIn("oracle_file", eval_only)
        self.assertIn("oracle_sha256", eval_only)

        # packaging_assistance contem modelo e registro de human_validation
        pkg_assist = manifest["packaging_assistance"]
        self.assertEqual(pkg_assist["packaging_assistance_model"], "gemini-3.7-flash")
        self.assertIn(pkg_assist["human_validation"], ["pending", False, "false", True])
        if manifest.get("freeze_review_status") == "approved":
            self.assertIn("human_validation", manifest)
            self.assertIn("reviewer", manifest["human_validation"])
            self.assertIn("scope", manifest["human_validation"])
