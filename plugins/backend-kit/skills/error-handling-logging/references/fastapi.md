# Errors, request IDs, logs and health: FastAPI

A reference shape. Match the project's names. If an API here does not match the installed version, look it up before using it.

## Request id and access log

```python
# app/observability.py
import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone

from fastapi import Request

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")
SAFE_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
log = logging.getLogger("app")

# Attributes every LogRecord has; anything else was passed through `extra=`.
STANDARD = set(logging.makeLogRecord({}).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {
            "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname.lower(),
            "message": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        line.update({k: v for k, v in record.__dict__.items() if k not in STANDARD})
        if record.exc_info:
            line["exception"] = self.formatException(record.exc_info)
        return json.dumps(line, default=str)


def setup_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=level, handlers=[handler], force=True)


async def request_context(request: Request, call_next):
    incoming = request.headers.get("X-Request-ID", "")
    request_id = incoming if SAFE_ID.match(incoming) else uuid.uuid4().hex
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        log.info(
            "request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - started) * 1000),
            },
        )
        return response
    finally:
        request_id_var.reset(token)
```

Register it: `app.middleware("http")(request_context)`, and call `setup_logging(settings.log_level)` once at startup.

## Error envelope and handlers

```python
# app/errors.py
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.observability import request_id_var

log = logging.getLogger("app")

CODES = {
    400: "validation_error",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    422: "validation_error",
    429: "rate_limited",
    502: "upstream_error",
    503: "upstream_error",
}


def envelope(status: int, code: str, message: str, details=None, headers=None):
    request_id = request_id_var.get()
    error = {"code": code, "message": message, "request_id": request_id}
    if details:
        error["details"] = details
    all_headers = {"X-Request-ID": request_id, **(headers or {})}
    return JSONResponse({"error": error}, status_code=status, headers=all_headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        code = CODES.get(exc.status_code, "error")
        return envelope(exc.status_code, code, str(exc.detail), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(part) for part in err["loc"][1:]), "message": err["msg"]}
            for err in exc.errors()
        ]
        return envelope(422, "validation_error", "Some fields are not valid", details)

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        log.exception("unhandled_error")
        return envelope(500, "internal_error", "Something went wrong")
```

Registering the handler on Starlette's `HTTPException` also covers unknown routes (404) and wrong methods (405), which FastAPI's own `HTTPException` handler alone would miss.

For domain errors, define one base class with `status` and `code` attributes, raise subclasses from services, and add one more handler that turns them into `envelope(...)`.

## Health

```python
# app/routers/health.py
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.deps import get_db

router = APIRouter()


@router.get("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"
    body = {
        "status": "ok" if db_status == "ok" else "degraded",
        "db": db_status,
        "llm_mode": settings.llm_mode,
        "model": settings.llm_primary_model,
        "version": settings.version,
    }
    return JSONResponse(body, status_code=200 if db_status == "ok" else 503)
```

## Tests

```python
def test_unknown_route_uses_the_envelope(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    body = response.json()["error"]
    assert body["code"] == "not_found"
    assert body["request_id"] == response.headers["X-Request-ID"]


def test_incoming_request_id_is_echoed(client):
    response = client.get("/api/health", headers={"X-Request-ID": "abc-123"})
    assert response.headers["X-Request-ID"] == "abc-123"


def test_unexpected_error_hides_details(client_no_raise):
    response = client_no_raise.get("/api/_test/boom")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "ZeroDivisionError" not in response.text
```

`TestClient` re-raises server exceptions by default. For the last test, build the client with `TestClient(app, raise_server_exceptions=False)` and add a route that raises, registered only in tests.

## Note

The catch-all `Exception` handler runs outside the HTTP middleware, so the id is read from the context variable in `envelope` and set on the response there. Check in the test above that the header and the body carry the same id; if they do not in the installed version, move the request-id logic into a pure ASGI middleware.
