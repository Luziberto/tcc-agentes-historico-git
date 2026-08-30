import unittest

import git


class TestGitCloneUnsafeProtocol(unittest.TestCase):
    def test_clone_from_unsafe_ext_protocol_rejected(self):
        # In vulnerable code (V): UnsafeOptionsUsedError does not exist and clone_from does not validate protocol.
        # In fixed code (F): UnsafeOptionsUsedError is raised on unsafe protocols by default.
        unsafe_exc_cls = getattr(git.exc, "UnsafeOptionsUsedError", None)
        self.assertIsNotNone(unsafe_exc_cls, "UnsafeOptionsUsedError must be defined in git.exc")
        with self.assertRaises(unsafe_exc_cls):
            git.Repo.clone_from("ext::sh -c touch% /tmp/foo", "/tmp/dummy_dst")

    def test_unsafe_options_detector(self):
        self.assertTrue(hasattr(git.Repo, "unsafe_options"), "unsafe_options method must be present on Repo")
        self.assertTrue(git.Repo.unsafe_options("ext::ssh"))
        self.assertTrue(git.Repo.unsafe_options("https://example.com/repo", ["--upload-pack=touch foo"]))
        self.assertTrue(git.Repo.unsafe_options("https://example.com/repo", ["-c protocol.ext.allow=always"]))
        self.assertFalse(git.Repo.unsafe_options("https://github.com/gitpython-developers/GitPython"))


if __name__ == "__main__":
    unittest.main()
