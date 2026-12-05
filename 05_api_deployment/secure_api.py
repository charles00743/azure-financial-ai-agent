
import os
import secrets

from dotenv import load_dotenv
from fastapi import Request
from fastapi.responses import JSONResponse

from agent_api import app

# 1. Load environment variables
load_dotenv()

# 2. Retrieve the API authentication token
API_TOKEN = os.getenv("FINANCIAL_API_TOKEN")

# 3. Fail securely if the token is missing
if not API_TOKEN:
    raise RuntimeError("FINANCIAL_API_TOKEN is not configured.")

# 4. Define public endpoints
PUBLIC_PATHS = {"/health"}


# 5. Protect API endpoints using authentication middleware
@app.middleware("http")
async def authenticate_request(request: Request, call_next):

    # Allow unauthenticated health checks
    if request.url.path in PUBLIC_PATHS:
        return await call_next(request)

    # Retrieve the Authorization header
    authorization = request.headers.get("Authorization", "")

    # Validate the Bearer authentication scheme
    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token:
        return JSONResponse(
            status_code=401,
            content={"detail": "Authentication required."},
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Compare tokens using a timing-resistant function
    if not secrets.compare_digest(
        token.encode("utf-8"),
        API_TOKEN.encode("utf-8"),
    ):
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid API token."},
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Forward authenticated requests
    return await call_next(request)
