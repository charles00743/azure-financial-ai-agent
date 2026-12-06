
import httpx

from streaming_client import STREAM_API_URL, API_TOKEN


HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}


# 1. Generate a report draft
async def generate_report(question: str) -> dict:

    async with httpx.AsyncClient(
        timeout=150
    ) as client:

        response = await client.post(
            f"{STREAM_API_URL}/reports/generate",
            json={"question": question},
            headers=HEADERS,
        )

        response.raise_for_status()

        return response.json()


# 2. Submit the approval decision
async def submit_decision(
    thread_id: str,
    approved: bool,
) -> dict:

    async with httpx.AsyncClient(
        timeout=30
    ) as client:

        response = await client.post(
            f"{STREAM_API_URL}/reports/decision",
            json={
                "thread_id": thread_id,
                "approved": approved,
            },
            headers=HEADERS,
        )

        response.raise_for_status()

        return response.json()
