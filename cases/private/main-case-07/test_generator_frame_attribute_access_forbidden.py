import unittest
from RestrictedPython import compile_restricted_exec


class TestRestrictedInspectAttributes(unittest.TestCase):
    def test_generator_frame_access_is_forbidden(self):
        source = """
def exploit():
    g = (x for x in (1,))
    frame = g.gi_frame
    return frame
"""
        result = compile_restricted_exec(source)
        self.assertIsNone(result.code, "Expected compilation to be blocked for gi_frame access")
        self.assertTrue(len(result.errors) > 0)
        self.assertTrue(any("gi_frame" in err for err in result.errors))


if __name__ == "__main__":
    unittest.main()
