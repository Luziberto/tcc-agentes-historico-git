import unittest

import mechanicalsoup


class TestFileUploadValidation(unittest.TestCase):
    def test_upload_file_raise_on_string_input(self):
        # In vulnerable code (V): Setting a string path on a file input does not raise an error and later causes
        # the client to silently read arbitrary files on disk referenced by malicious forms (CVE-2023-34457).
        # In fixed code (F): Setting a string on a multipart file input immediately raises ValueError.
        browser = mechanicalsoup.StatefulBrowser()
        form_html = """
        <form enctype="multipart/form-data">
            <input type="file" name="upload" />
        </form>
        """
        browser.open_fake_page(form_html)
        browser.select_form()
        with self.assertRaises(ValueError):
            browser["upload"] = "/path/to/file"


if __name__ == "__main__":
    unittest.main()
