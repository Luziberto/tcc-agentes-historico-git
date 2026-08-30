import asyncio
import unittest
from starlette.datastructures import Headers
from starlette.formparsers import MultiPartParser, MultiPartException


class TestMultiPartSizeLimit(unittest.TestCase):
    def test_multipart_field_exceeding_max_part_size_raises(self):
        boundary = "------------------------boundary123"
        large_content = b"x" * (1024 * 1024 + 1)
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="large_field"\r\n\r\n'
        ).encode("utf-8") + large_content + f"\r\n--{boundary}--\r\n".encode("utf-8")

        async def stream_gen():
            yield body

        headers = Headers({
            "content-type": f"multipart/form-data; boundary={boundary}"
        })
        parser = MultiPartParser(headers=headers, stream=stream_gen())

        async def run_parse():
            return await parser.parse()

        with self.assertRaises(MultiPartException):
            asyncio.run(run_parse())


if __name__ == "__main__":
    unittest.main()
