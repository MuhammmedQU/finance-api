"""Simple X-Token authentication implemented as a FastAPI dependency."""

import os

from fastapi import Header, HTTPException, status


def verify_token(x_token: str | None = Header(default=None)) -> None:
    """Check the X-Token header. Raise 401 if it is missing or wrong.

    FastAPI converts the parameter name x_token into the header "X-Token".
    The expected token is read on every call from the API_TOKEN environment
    variable (default: secret-token-123).
    """
    expected_token = os.getenv("API_TOKEN", "secret-token-123")
    if x_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Token header.",
        )
    if x_token != expected_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid X-Token.",
        )