import unittest
from jwcrypto import jwk, jwt


class TestJWTUnexpectedType(unittest.TestCase):
    def test_encrypted_token_rejected_by_default(self):
        key = jwk.JWK(generate="oct", size=256)
        claims = {"testclaim": "test"}
        token = jwt.JWT(header={"alg": "A256KW", "enc": "A256GCM"}, claims=claims)
        token.make_encrypted_token(key)
        enctok = token.serialize()

        # In vulnerable code (V), default deserialization silently decrypts and accepts JWE.
        # In fixed code (F), default deserialization expects JWS and raises TypeError when encountering JWE.
        with self.assertRaises(TypeError):
            jwt.JWT(jwt=enctok, key=key)


if __name__ == "__main__":
    unittest.main()
