"""Structured logging setup for the project.

Every log line is emitted as a single-line JSON object so that the logs stay
machine-queryable in production *and* development. Development mode is opt-in
via the ``LOG_DEBUG`` environment variable (or the ``--debug`` CLI flag) and
adds more granular metadata (module, function, line, thread) plus ``DEBUG``
level events.

Usage::

    from utils.logging_utils import configure_logging, get_logger

    configure_logging(debug=args.debug)
    logger = get_logger(__name__)
    logger.info("pipeline started", extra={"layer": "bronze"})
"""

from __future__ import annotations

import inspect
import json
import logging
import os
import sys
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Iterator

SERVICE_NAME = "fine-tuning-chatgpt"

# Names that are already captured explicitly by the formatter. Everything else
# found on a LogRecord came from ``extra={...}`` and is merged into the payload.
_STANDARD_RECORD_ATTRS = frozenset(
    vars(logging.makeLogRecord({})).keys()
    | {
        "message",
        "asctime",
        "taskName",
    }
)

_LOG_CONTEXT: ContextVar[dict[str, Any]] = ContextVar("log_context", default={})

_configured = False
_debug_mode = False

_TRUE_VALUES = {"1", "true", "yes", "on", "y", "t"}


def is_debug_enabled(env_var: str = "LOG_DEBUG") -> bool:
    """Return whether debug mode is requested through the environment."""
    return os.getenv(env_var, "").strip().lower() in _TRUE_VALUES


def is_debug() -> bool:
    """Return whether the logging system is currently running in debug mode."""
    return _debug_mode


def set_log_context(**fields: Any) -> None:
    """Attach persistent metadata fields to all subsequent log records."""
    current = dict(_LOG_CONTEXT.get())
    current.update(fields)
    _LOG_CONTEXT.set(current)


def clear_log_context() -> None:
    """Remove any metadata previously attached with :func:`set_log_context`."""
    _LOG_CONTEXT.set({})


@contextmanager
def log_context(**fields: Any) -> Iterator[None]:
    """Temporarily attach metadata fields to log records."""
    token = _LOG_CONTEXT.set({**_LOG_CONTEXT.get(), **fields})
    try:
        yield
    finally:
        _LOG_CONTEXT.reset(token)


def _json_default(value: Any) -> Any:
    try:
        return str(value)
    except Exception:  # pragma: no cover - defensive fallback
        return repr(value)


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON with queryable metadata.

    Production fields: timestamp, level, logger, message, service,
    environment, process_id, context and any ``extra`` fields.

    Development mode keeps all of those fields (so queries still work) and
    additionally emits debug-level events and location/thread metadata.
    """

    def __init__(self, *, debug: bool = False, environment: str = "production"):
        super().__init__()
        self.debug = debug
        self.environment = environment

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": SERVICE_NAME,
            "environment": self.environment,
            "process_id": record.process,
        }

        if self.debug:
            payload.update(
                {
                    "debug": True,
                    "module": record.module,
                    "function": record.funcName,
                    "line": record.lineno,
                    "thread": record.threadName,
                    "thread_id": record.thread,
                }
            )

        context = _LOG_CONTEXT.get()
        if context:
            payload["context"] = context

        extras: dict[str, Any] = {}
        wrapped_extra = record.__dict__.get("_log_extra")
        if isinstance(wrapped_extra, dict):
            extras.update(wrapped_extra)
        for key, value in record.__dict__.items():
            if key in _STANDARD_RECORD_ATTRS or key == "_log_extra":
                continue
            extras.setdefault(key, value)
        for key, value in extras.items():
            target_key = key if key not in payload else f"extra_{key}"
            payload[target_key] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=_json_default)


def configure_logging(
    debug: bool | None = None,
    level: str | int | None = None,
    *,
    force: bool = False,
) -> logging.Logger:
    """Configure the root logger with the structured JSON formatter.

    Args:
        debug: Explicit debug flag. When ``None`` it falls back to the
            ``LOG_DEBUG`` environment variable.
        level: Explicit log level. Defaults to ``DEBUG`` in debug mode and
            ``LOG_LEVEL``/``INFO`` otherwise.
        force: Re-apply configuration even if it was already configured.
    """
    global _configured, _debug_mode

    if _configured and not force:
        return logging.getLogger()

    if debug is None:
        debug = is_debug_enabled()

    if level is None:
        level = "DEBUG" if debug else os.getenv("LOG_LEVEL", "INFO").upper()
    if isinstance(level, str):
        level = logging.getLevelName(level.upper())
        if not isinstance(level, int):
            level = logging.INFO

    environment = os.getenv("LOG_ENV") or ("development" if debug else "production")

    root = logging.getLogger()
    for handler in list(root.handlers):
        if getattr(handler, "_project_handler", False):
            root.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter(debug=debug, environment=environment))
    handler.setLevel(level)
    handler._project_handler = True  # type: ignore[attr-defined]

    root.addHandler(handler)
    root.setLevel(level)

    _configured = True
    _debug_mode = debug
    return root


class StructuredLogger(logging.LoggerAdapter):
    """Logger adapter that allows arbitrary ``extra`` metadata keys.

    Standard :mod:`logging` forbids ``extra`` keys that collide with
    ``LogRecord`` attributes (``filename``, ``module``, ``name``, ...). This
    adapter stores all caller metadata under a private record attribute and
    the formatter merges it back into the JSON payload.
    """

    def process(self, msg: Any, kwargs: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
        extra = kwargs.pop("extra", None)
        if extra:
            kwargs["extra"] = {"_log_extra": dict(extra)}
        return msg, kwargs

    @property
    def name(self) -> str:
        return self.logger.name


def get_logger(name: str | None = None) -> StructuredLogger:
    """Return a module logger, configuring logging on first use."""
    if not _configured:
        configure_logging()
    if name is None:
        frame = inspect.currentframe()
        caller = frame.f_back if frame is not None else None
        name = (
            caller.f_globals.get("__name__", __name__)
            if caller is not None
            else __name__
        )
    return StructuredLogger(logging.getLogger(name), {})


__all__ = [
    "JsonFormatter",
    "StructuredLogger",
    "clear_log_context",
    "configure_logging",
    "get_logger",
    "is_debug",
    "is_debug_enabled",
    "log_context",
    "set_log_context",
]
