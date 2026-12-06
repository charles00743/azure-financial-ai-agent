
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv


# 1. Load project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_URL = os.environ["FINANCIAL_API_URL"].rstrip("/")
API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]

REQUEST_TIMEOUT = 150


# 2. Send an asynchronous request to the Azure agent
async def ask_agent(question: str) -> dict:

    payload = {
        "question": question
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_TOKEN}",
    }

    async with httpx.AsyncClient(
        timeout=REQUEST_TIMEOUT
    ) as client:

        response = await client.post(
            f"{API_URL}/chat",
            json=payload,
            headers=headers,
        )

        response.raise_for_status()

        return response.json()


# 3. Check the availability of the Azure API
async def check_health() -> dict:

    async with httpx.AsyncClient(timeout=30) as client:

        response = await client.get(
            f"{API_URL}/health"
        )

        response.raise_for_status()

        return response.json()
