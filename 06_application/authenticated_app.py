import os
import secrets
from pathlib import Path

import chainlit as cl

from dotenv import load_dotenv


# 1. Load application configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


# 2. Load authentication credentials
APP_USERNAME = os.environ["CHAINLIT_USERNAME"]
APP_PASSWORD = os.environ["CHAINLIT_PASSWORD"]

if not APP_USERNAME or not APP_PASSWORD:
    raise RuntimeError("Login credentials are missing.")

if not os.environ.get("CHAINLIT_AUTH_SECRET"):
    raise RuntimeError("Authentication secret is missing.")


# 3. Reuse the existing application handlers
from download_app import main, start


# 4. Authenticate the user
@cl.password_auth_callback
def authenticate(
    username: str,
    password: str,
):

    username_valid = secrets.compare_digest(
        username.encode(),
        APP_USERNAME.encode(),
    )

    password_valid = secrets.compare_digest(
        password.encode(),
        APP_PASSWORD.encode(),
    )

    if username_valid and password_valid:

        return cl.User(
            identifier=username,
            metadata={
                "role": "admin",
                "provider": "credentials",
            },
        )

    return None