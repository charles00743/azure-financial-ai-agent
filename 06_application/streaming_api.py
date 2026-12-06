
import asyncio
import json
import logging
import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from streaming_agent import stream_financial_agent


# 1. Configure the API
app = FastAPI(
    title="Financial Agent Streaming API",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    },
)

logger = logging.getLogger(__name__)

API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]

if not API_TOKEN:
    raise RuntimeError("API token is missing.")

REQUEST_TIMEOUT = 120


# 2. Validate incoming requests
class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    question: str = Field(
        min_length=1,
        max_length=10000,
    )


# 3. Verify the authentication token
def verify_token(authorization: str | None):

    scheme, _, token = (
        authorization or ""
    ).partition(" ")

    if (
        scheme.lower() != "bearer"
        or not token
        or not secrets.compare_digest(
            token.encode(),
            API_TOKEN.encode(),
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


# 4. Encode events as NDJSON
def encode_event(event: dict) -> str:

    return json.dumps(
        event,
        ensure_ascii=False,
    ) + "\n"


# 5. Generate streaming response events
async def generate_events(question: str):

    try:

        async with asyncio.timeout(REQUEST_TIMEOUT):

            async for event in stream_financial_agent(
                question
            ):

                yield encode_event(event)

    except TimeoutError:

        yield encode_event({
            "type": "error",
            "content": "Agent execution timed out.",
        })

    except asyncio.CancelledError:

        raise

    except Exception:

        logger.exception("Streaming workflow failed.")

        yield encode_event({
            "type": "error",
            "content": "Agent execution failed.",
        })


# 6. Health endpoint
@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "service": "financial-streaming-api",
    }


# 7. Authenticated streaming endpoint
@app.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    authorization: str | None = Header(default=None),
):

    verify_token(authorization)

    return StreamingResponse(
        generate_events(request.question),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
        },
    )
