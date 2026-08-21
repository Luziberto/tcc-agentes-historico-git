from pathlib import Path
import subprocess
import tempfile
import unittest

from tcc_pilot.docker_runner import ensure_container_readable


class DockerReadableTests(unittest.TestCase):
    def test_ensure_container_readable_allows_uid_65534(self):
        with tempfile.TemporaryDirectory() as directory:
            tests = Path(directory) / "generated_tests"
            tests.mkdir(mode=0o700)
            sample = tests / "test_sample.py"
            sample.write_text("assert True\n", encoding="utf-8")
            tests.chmod(0o700)
            sample.chmod(0o600)

            ensure_container_readable(tests)

            result = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "--user",
                    "65534:65534",
                    "--mount",
                    f"type=bind,src={tests.resolve()},dst=/generated_tests,readonly",
                    "tcc-pilot/toy-path-policy:vulnerable",
                    "python",
                    "-c",
                    "from pathlib import Path; print(Path('/generated_tests/test_sample.py').read_text())",
                ],
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(
                result.returncode,
                0,
                msg=f"stdout={result.stdout!r} stderr={result.stderr!r}",
            )
            self.assertIn("assert True", result.stdout)
