"""Response schemas for the health check endpoint."""

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response body for GET /health.

    Deliberately static and dependency-free: this endpoint answers "is the
    process up and serving requests", not "are its dependencies healthy".
    A deep check that also verifies the database and any external services
    is a distinct, heavier endpoint (`/health/deep`, per spec §10.2) added
    once there is a database connection and an LLM integration to check.
    """

    status: Literal["ok"]
    service: str
