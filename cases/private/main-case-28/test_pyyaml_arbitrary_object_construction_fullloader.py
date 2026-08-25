import unittest
import yaml
from yaml.constructor import ConstructorError


class TestPyYAMLArbitraryObjectConstructionFullLoader(unittest.TestCase):
    def test_full_loader_rejects_arbitrary_python_object_new_constructor(self):
        # In V (CVE-2020-14343 / GHSA-8q59-q68h-6hv4 / CWE-20):
        # yaml.FullLoader and yaml.full_load() permit constructors such as
        # 'tag:yaml.org,2002:python/object/new:', 'tag:yaml.org,2002:python/object:',
        # and 'tag:yaml.org,2002:python/module:'.
        # An attacker can supply untrusted YAML that instantiates arbitrary Python classes or imports modules.
        #
        # In F (a001f27):
        # FullLoader removes python/object, python/object/new, and python/module constructors
        # (relegating them strictly to UnsafeLoader).
        # Attempting to load these tags with full_load() raises a ConstructorError.

        untrusted_yaml_payload = "!!python/object/new:tuple [ [1, 2, 3] ]"

        with self.assertRaises(
            ConstructorError,
            msg="Vulnerability detected! FullLoader accepted !!python/object/new constructor.",
        ):
            yaml.full_load(untrusted_yaml_payload)

    def test_full_loader_rejects_python_module_constructor(self):
        untrusted_module_payload = "!!python/module:math"

        with self.assertRaises(
            ConstructorError,
            msg="Vulnerability detected! FullLoader accepted !!python/module constructor.",
        ):
            yaml.full_load(untrusted_module_payload)


if __name__ == "__main__":
    unittest.main()
