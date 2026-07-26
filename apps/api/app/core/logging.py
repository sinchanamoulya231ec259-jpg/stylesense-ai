"""Logging configuration.

Plain, structured-ish text logging for Sprint 0. The spec calls for
per-request-ID structured JSON logging once there are real requests to
trace (Sprint 4+, once the recommendation pipeline has stages worth
timing). Introducing that machinery now, before any request does
meaningful work, would be complexity with nothing to justify it.
"""

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger once, at process startup.

    Idempotent: safe to call multiple times (e.g. once from the app
    factory, once from a test fixture) without duplicating handlers.
    """
    root = logging.getLogger()
    if root.handlers:
        return

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)s %(name)s: %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S%z",
        )
    )
    root.addHandler(handler)
    root.setLevel(level)
