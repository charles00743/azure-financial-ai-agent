import os

from pathlib import Path

import httpx

from dotenv import load_dotenv


# 1. Load API configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_URL = os.getenv(
    "FINANCIAL_STREAM_API_URL",
    "http://127.0.0.1:8004",
).rstrip("/")

API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]


# 2. Send authenticated API requests
async def request_api(
    method,
    path,
    payload=None,
    binary=False,
):

    async with httpx.AsyncClient(
        timeout=150.0
    ) as client:

        response = await client.request(
            method,
            f"{API_URL}{path}",
            json=payload,
            headers={
                "Authorization":
                    f"Bearer {API_TOKEN}"
            },
        )

        response.raise_for_status()

        if binary:

            return response.content

        return response.json()


# 3. Execute deterministic calculations
async def calculate(question):

    return await request_api(
        "POST",
        "/v4/calculate",
        {"question": question},
    )


# 4. Create a report
async def create_report(question):

    return await request_api(
        "POST",
        "/v4/reports",
        {"question": question},
    )


# 5. Retrieve a report
async def get_report(report_id):

    return await request_api(
        "GET",
        f"/v4/reports/{report_id}",
    )


# 6. List pending reports
async def list_pending():

    return await request_api(
        "GET",
        "/v4/reports/pending",
    )


# 7. Submit the approval decision
async def decide_report(report_id, approved):

    return await request_api(
        "POST",
        f"/v4/reports/{report_id}/decision",
        {"approved": approved},
    )


# 8. Download a report
async def download_report(report_id, format):

    return await request_api(
        "GET",
        f"/v4/reports/{report_id}/download"
        f"?format={format}",
        binary=True,
    )