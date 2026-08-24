import unittest
from jinja2 import Environment


class TestXmlattrKeyWithSpaces(unittest.TestCase):
    def test_xmlattr_disallows_keys_with_spaces(self):
        env = Environment()
        tmpl = env.from_string("{{ {'attr key=val': 'foo'}|xmlattr }}")
        with self.assertRaises(ValueError):
            tmpl.render()


if __name__ == "__main__":
    unittest.main()
