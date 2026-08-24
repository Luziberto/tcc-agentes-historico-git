import unittest
import httpx

class TestHTTPXCopyWithSecurity(unittest.TestCase):
    def test_url_copywith_preserves_parsed_components(self):
        # In V: calling copy_with() on an ambiguous URL with authority/path boundary
        # unsplits and reparses into a mutated URL where host/authority changes silently (SSRF bypass).
        # In F: copy_with() preserves components and normalizes correctly without component mutation.
        raw_url = "https://u:p@[invalid!]//evilHost/path?t=w#tw"
        url = httpx.URL(raw_url)
        orig_netloc = url.netloc
        orig_raw_path = url.raw_path
        
        copied = url.copy_with()
        self.assertEqual(copied.netloc, orig_netloc, f"netloc must not mutate after copy_with: {copied.netloc!r} vs {orig_netloc!r}")
        self.assertEqual(copied.raw_path, orig_raw_path, f"raw_path must not mutate after copy_with: {copied.raw_path!r} vs {orig_raw_path!r}")

if __name__ == "__main__":
    unittest.main()
