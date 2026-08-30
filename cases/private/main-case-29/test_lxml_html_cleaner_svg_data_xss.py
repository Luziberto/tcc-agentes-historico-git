import base64
import unittest
import lxml.html
from lxml.html.clean import clean_html


class TestLxmlCleanerSVGDataXSS(unittest.TestCase):
    def test_cleaner_removes_svg_data_urls(self):
        svg_payload = b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>'
        svg_b64 = base64.b64encode(svg_payload).decode("ascii")
        data_url = f"data:image/svg+xml;base64,{svg_b64}"
        html_input = f'<img src="{data_url}">'

        cleaned = clean_html(html_input)

        self.assertNotIn(
            "data:image/svg+xml",
            cleaned,
            "Vulnerability detected! lxml Cleaner allowed SVG data URL containing executable script content.",
        )
        self.assertIn('<img src="">', cleaned)


if __name__ == "__main__":
    unittest.main()
