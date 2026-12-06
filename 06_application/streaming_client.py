
import os
import json
from pathlib import Path

import httpx
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

STREAM_API_URL = os.getenv(
    "FINANCIAL_STREAM_API_URL",
    "http://127.0.0.1:8004",
).rstrip("/")

API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]


# Stream financial workflow events
async def stream_agent(question: str):

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(
        timeout=150
    ) as client:

        async with client.stream(
            "POST",
            f"{STREAM_API_URL}/chat/stream",
            json={"question": question},
            headers=headers,
        ) as response:

            response.raise_for_status()

            async for line in response.aiter_lines():

                if line.strip():

                    yield json.loads(line)
