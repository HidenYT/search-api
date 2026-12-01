import logging
import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


logger = logging.getLogger("api")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()

        body = await request.body()

        logger.info(
            "Incoming request | method=%s | path=%s | body=%s",
            request.method,
            request.url.path,
            body.decode("utf-8", errors="replace"),
        )

        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        logger.info(
            "Outgoing response | method=%s | path=%s | status=%s | duration=%.3fs",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        return response
