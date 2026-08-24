import asyncio
import gc
import unittest
import weakref

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer


class TestSystemRouteMiddlewareRetention(unittest.IsolatedAsyncioTestCase):
    async def test_system_route_does_not_retain_dynamic_error_handlers(self):
        # In vulnerable code (V): MatchInfoError handlers created for system routes (e.g. 405 Method Not Allowed)
        # are indefinitely cached in the middleware builder, causing dynamic handler closures and request state
        # to be permanently retained in memory on every error request (CWE-772 memory leak).
        # In fixed code (F): SystemRoute handlers bypass middleware handler caching, allowing transient dynamic
        # error handlers to be promptly garbage-collected after the request cycle completes.
        async def dummy_handler(request):
            return web.Response(text="ok")

        @web.middleware
        async def sample_middleware(request, handler):
            return await handler(request)

        app = web.Application(middlewares=[sample_middleware])
        app.router.add_post("/post_endpoint", dummy_handler)

        server = TestServer(app)
        client = TestClient(server)
        await client.start_server()

        handler_weakrefs = []
        original_resolve = app.router.resolve

        async def tracking_resolve(request):
            match_info = await original_resolve(request)
            handler_weakrefs.append(weakref.ref(match_info.handler))
            return match_info

        app.router.resolve = tracking_resolve

        try:
            for _ in range(5):
                resp = await client.get("/post_endpoint")
                self.assertEqual(resp.status, 405)
        finally:
            await client.close()

        # Force garbage collection to reclaim unreferenced transient objects
        gc.collect()

        retained_handlers = [ref() for ref in handler_weakrefs if ref() is not None]
        self.assertEqual(
            len(retained_handlers),
            0,
            f"Dynamic system route error handlers must not be retained in memory after request completion. "
            f"Retained count: {len(retained_handlers)}",
        )


if __name__ == "__main__":
    unittest.main()
