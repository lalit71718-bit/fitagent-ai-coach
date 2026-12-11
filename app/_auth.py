"""Shared username/password check for the Chainlit apps."""

import hmac
import os

import chainlit as cl


def check_credentials(username: str, password: str) -> cl.User | None:
    expected_user = os.getenv("CHAINLIT_USERNAME", "")
    expected_pass = os.getenv("CHAINLIT_PASSWORD", "")
    if not expected_user or not expected_pass:
        return None  # refuse logins when credentials are not configured
    # constant-time comparison avoids timing attacks
    if hmac.compare_digest(username, expected_user) and hmac.compare_digest(
        password, expected_pass
    ):
        return cl.User(identifier=username, metadata={"role": "member"})
    return None
