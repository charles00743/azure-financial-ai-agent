
import asyncio
import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse


app = FastAPI(
    title="Streaming API Demo",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    },
)


# 1. Generate demonstration workflow events
async def generate_events():

    events = [
        {"type": "status", "content": "Request received"},
        {"type": "status", "content": "Supervisor analyzing task"},
        {"type": "status", "content": "Regulatory Agent executing"},
        {"type": "status", "content": "Risk Agent executing"},
        {"type": "answer", "content": "Expected Shortfall: EUR 46,756.06"},
        {"type": "done"},
    ]

    for event in events:

        yield json.dumps(event) + "\n"

        await asyncio.sleep(1)


# 2. Expose a streaming endpoint
@app.get("/stream")
async def stream():

    return StreamingResponse(
        generate_events(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
        },
    )
