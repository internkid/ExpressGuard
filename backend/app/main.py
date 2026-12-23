import logging
import re

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from backend.app.api.users import router as user_router
from backend.app.api.auth import router as auth_router
from backend.app.api.ingestion import router as ingestion_router
from backend.app.api.analyses import router as analyses_router
from backend.app.api.rules import router as rules_router
from backend.app.core.config import settings
from backend.app.core.database import SessionLocal
from backend.app.core.limiter import limiter
from backend.app.services.rules.seed_rules import seed_rules


logger = logging.getLogger("express_guard")


class SensitiveDataFilter(logging.Filter):
    _patterns = (
        (re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s,]+"), r"\1[REDACTED]"),
        (re.compile(r"(?i)(\b(?:token|password|passwd|secret|credential)\b\s*[=:]\s*)[^\s,;]+"), r"\1[REDACTED]"),
        (re.compile(r"(?is)(\b(?:body_text|eml_body|email_body)\b\s*[=:]\s*).*$"), r"\1[REDACTED]"),
    )

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for pattern, replacement in self._patterns:
            message = pattern.sub(replacement, message)
        record.msg = message
        record.args = ()
        return True


_sensitive_data_filter = SensitiveDataFilter()
for _logger_name in ("", "express_guard", "uvicorn.access", "uvicorn.error"):
    logging.getLogger(_logger_name).addFilter(_sensitive_data_filter)


app = FastAPI(
    title="Express-Guard API",
    description="Email Security and Threat Detection API",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = [
        {
            "loc": list(error.get("loc", [])),
            "msg": error.get("msg", "Invalid value"),
            "type": error.get("type", "value_error"),
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unhandled exception on %s %s",
        request.method,
        request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred.",
        },
    )


app.include_router(user_router)
app.include_router(auth_router)
app.include_router(ingestion_router)
app.include_router(analyses_router)
app.include_router(rules_router)


with SessionLocal() as _seed_session:
    seed_rules(_seed_session)


@app.get("/")
def root():
    return {
        "message": "Express-Guard API is running",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }