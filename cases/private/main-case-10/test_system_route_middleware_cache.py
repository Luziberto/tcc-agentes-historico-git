import unittest

from aiohttp import web, web_app
from aiohttp.test_utils import TestClient, TestServer


class TestSystemRouteMiddlewareLeakage(unittest.IsolatedAsyncioTestCase):
    async def test_system_route_does_not_pollute_middleware_cache(self):
        # In fixed code (F): web_app._cached_build_middleware exists and system routes (like 405 Method Not Allowed) do not pollute cache.
        # In vulnerable code (V): web_app._build_middlewares has unbound lru_cache(None), polluting memory/cache on every 405 error with new handler.
        cached_builder = getattr(web_app, "_cached_build_middleware", None)
        self.assertIsNotNone(cached_builder, "_cached_build_middleware must exist in web_app")

        cached_builder.cache_clear()

        async def dummy_handler(request):
            return web.Response(text="ok")

        @web.middleware
        async def sample_middleware(request, handler):
            return await handler(request)

        app = web.Application(middlewares=[sample_middleware])
        app.router.add_post("/endpoint", dummy_handler)

        server = TestServer(app)
        client = TestClient(server)
        await client.start_server()
        try:
            for _ in range(5):
                resp = await client.get("/endpoint")
                self.assertEqual(resp.status, 405)
            self.assertLess(cached_builder.cache_info().currsize, 5)
        finally:
            await client.close()


if __name__ == "__main__":
    unittest.main()
