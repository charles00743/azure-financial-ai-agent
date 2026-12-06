import httpx

from streaming_client import (
    STREAM_API_URL,
    API_TOKEN,
)


# Download an approved report from the backend
async def download_report(
    report_id: str,
    file_format: str,
) -> bytes:

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
    }

    async with httpx.AsyncClient(
        timeout=30
    ) as client:

        response = await client.get(
            f"{STREAM_API_URL}/reports/"
            f"{report_id}/download",
            params={
                "format": file_format,
            },
            headers=headers,
        )

        response.raise_for_status()

        return response.content