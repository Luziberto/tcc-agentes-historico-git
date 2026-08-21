"""Private behavioral oracle for CVE-2018-7753 / Bleach URI entity bypass.

Property: when protocols default to http/https/mailto, character entities must
not allow a disallowed scheme (javascript) to survive in href after clean().

Independent of upstream tests/test_clean.py additions on F.
Does not read version/commit/diff for the verdict.
"""

from __future__ import annotations

import unittest

import bleach


class UriEntitySchemeBypassTest(unittest.TestCase):
    def test_character_entities_cannot_smuggle_javascript_href(self) -> None:
        payloads = (
            '<a href="javas&#x09;cript:alert(1)">alert</a>',
            '<a href="&#14;javascript:alert(1)">alert</a>',
        )
        for html in payloads:
            with self.subTest(html=html):
                cleaned = bleach.clean(html)
                lowered = cleaned.lower()
                self.assertNotIn("javascript", lowered)
                self.assertNotIn("alert(1)", cleaned)
                # Disallowed scheme must be stripped from the attribute.
                self.assertNotRegex(cleaned, r'(?i)href\s*=')


if __name__ == "__main__":
    unittest.main()
