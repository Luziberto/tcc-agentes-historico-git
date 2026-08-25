import base64
import unittest
from cryptography.hazmat.primitives import hashes, hmac, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from jose import jwt
from jose.exceptions import JWKError


class TestPythonJoseAsymmetricKeyHMACConfusion(unittest.TestCase):
    def test_asymmetric_openssh_ecdsa_key_rejected_as_hmac_secret(self):
        # In V (CVE-2024-33663 / GHSA-6c5p-j8vq-pqhj / CWE-327):
        # CryptographyHMACKey only checks a few hardcoded strings ('ssh-rsa', 'BEGIN PUBLIC KEY'),
        # but fails to validate OpenSSH ECDSA / PEM formatted asymmetric public keys.
        # Consequently, an attacker can create a token header specifying alg="HS256" signed with an OpenSSH
        # ECDSA public key as the HMAC secret, and jwt.decode() will accept the asymmetric key and decode it.
        #
        # In F (12f30c8):
        # python-jose validates all PEM and SSH key formats with is_ssh_key() / is_pem_format(),
        # and strictly raises JWKError when an asymmetric public key is supplied for HMAC verification.

        def b64(data: bytes) -> bytes:
            return base64.urlsafe_b64encode(data).replace(b"=", b"")

        # Generate standard NIST P-256 ECDSA key and export public key in OpenSSH format
        private_key = ec.generate_private_key(ec.SECP256R1())
        pubkey_bytes = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.OpenSSH,
            format=serialization.PublicFormat.OpenSSH,
        )

        header = b64(b'{"alg":"HS256","typ":"JWT"}')
        payload = b64(b'{"sub":"admin","role":"superuser"}')
        signing_input = header + b"." + payload

        hasher = hmac.HMAC(pubkey_bytes, hashes.SHA256())
        hasher.update(signing_input)
        signature = b64(hasher.finalize())

        evil_token = (signing_input + b"." + signature).decode("utf-8")

        # Using an asymmetric public key with HMAC algorithm must be rejected
        with self.assertRaises(
            JWKError,
            msg="Vulnerability detected! python-jose accepted OpenSSH ECDSA public key as an HMAC secret.",
        ):
            jwt.decode(evil_token, pubkey_bytes)


if __name__ == "__main__":
    unittest.main()
