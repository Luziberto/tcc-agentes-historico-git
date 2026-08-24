import tempfile
import unittest
from unittest.mock import patch

from cookiecutter import vcs


class TestMercurialCheckoutSanitization(unittest.TestCase):
    def test_hg_checkout_option_injection_sanitized(self):
        calls = []

        def mock_check_output(cmd, *args, **kwargs):
            calls.append(cmd)
            return b""

        with patch.object(vcs, "is_vcs_installed", return_value=True):
            with patch.object(vcs.subprocess, "check_output", side_effect=mock_check_output):
                with tempfile.TemporaryDirectory() as td:
                    vcs.clone(
                        repo_url="hg+https://example.com/repo",
                        checkout="--config=alias.checkout=!echo pwned",
                        clone_to_dir=td,
                        no_input=True,
                    )

        self.assertEqual(len(calls), 2)
        checkout_cmd = calls[1]
        # In vulnerable code (V): ['hg', 'checkout', '--config=...'] -> lacks '--' option delimiter
        # In fixed code (F): ['hg', 'checkout', '--', '--config=...']
        self.assertEqual(
            checkout_cmd,
            ["hg", "checkout", "--", "--config=alias.checkout=!echo pwned"],
        )


if __name__ == "__main__":
    unittest.main()
