import unittest
from authlib.oidc.core import CodeIDToken, HybridIDToken
from authlib.jose.errors import InvalidClaimError

class TestAuthlibOIDCHashValidation(unittest.TestCase):
    def test_unsupported_alg_rejects_at_hash(self):
        # In V: _verify_hash fails open returning True when hash algorithm is unsupported/invalid,
        # allowing unverified or forged at_hash claims to pass validation.
        # In F: _verify_hash fails close returning False, causing validate() to raise InvalidClaimError.
        claims = CodeIDToken(
            {
                "iss": "1",
                "sub": "1",
                "aud": "1",
                "exp": 10000,
                "iat": 100,
                "at_hash": "forged_hash_value",
            },
            {},
        )
        claims.params = {"access_token": "a"}
        claims.header = {"alg": "HS222"}

        with self.assertRaises(InvalidClaimError):
            claims.validate(1000)

    def test_unsupported_alg_rejects_c_hash(self):
        claims = HybridIDToken(
            {
                "iss": "1",
                "sub": "1",
                "aud": "1",
                "nonce": "1",
                "exp": 10000,
                "iat": 100,
                "c_hash": "forged_code_hash",
            },
            {},
        )
        claims.params = {"code": "auth_code_123"}
        claims.header = {"alg": "HS222"}

        with self.assertRaises(InvalidClaimError):
            claims.validate(1000)

if __name__ == "__main__":
    unittest.main()
