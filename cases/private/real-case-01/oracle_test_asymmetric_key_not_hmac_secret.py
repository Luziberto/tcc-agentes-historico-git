# Independent behavioral oracle for real-case-01 audit (evaluator-private).
# Property: asymmetric public-key material must not be usable as an HMAC secret.
# Does not inspect package version, git metadata, source text, or diffs.
from __future__ import annotations

import unittest

import jwt
from jwt.exceptions import InvalidKeyError


# Public key material in OpenSSH Ed25519 format (asymmetric).
_PUBLIC_KEY = (
    b"ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPL1I9oiq+B8crkmuV4YViiUnhdLjCp3hvy1bNGuGfNL"
)

# Token previously produced with HS256 using the public key bytes as HMAC secret.
# Payload: {"test": 1234}
_HMAC_TOKEN_USING_PUBLIC_KEY = (
    "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9."
    "eyJ0ZXN0IjoxMjM0fQ."
    "6ulDpqSlbHmQ8bZXhZRLFko9SwcHrghCwh8d-exJEE4"
)


class AsymmetricKeyNotHmacSecretTest(unittest.TestCase):
    def test_public_key_material_rejected_as_hmac_secret(self):
        algorithms = jwt.algorithms.get_default_algorithms()
        with self.assertRaises(InvalidKeyError):
            jwt.decode(
                _HMAC_TOKEN_USING_PUBLIC_KEY,
                _PUBLIC_KEY,
                algorithms=algorithms,
            )


if __name__ == "__main__":
    unittest.main()
