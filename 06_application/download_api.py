from typing import Literal
from uuid import UUID

from fastapi import Header, HTTPException, Response

from report_api import app, verify_token
from report_workflow import report_graph, REPORT_DIR
from report_exporter import generate_pdf


# 1. Download an approved financial report
@app.get("/reports/{report_id}/download")
async def download_report(
    report_id: UUID,
    format: Literal["md", "pdf"] = "md",
    authorization: str | None = Header(default=None),
):

    # 2. Authenticate the request
    verify_token(authorization)

    report_id = str(report_id)

    config = {
        "configurable": {
            "thread_id": report_id,
        },
    }

    # 3. Retrieve the approval state
    snapshot = await report_graph.aget_state(
        config
    )

    if not snapshot.values:

        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    if snapshot.values.get("status") != "approved":

        raise HTTPException(
            status_code=403,
            detail="Report has not been approved.",
        )

    # 4. Locate the approved report
    report_path = (
        REPORT_DIR
        / f"risk_report_{report_id}.md"
    )

    if not report_path.is_file():

        raise HTTPException(
            status_code=404,
            detail="Report file not found.",
        )

    report = report_path.read_text(
        encoding="utf-8"
    )

    # 5. Select the requested file format
    if format == "pdf":

        content = generate_pdf(report)

        media_type = "application/pdf"

    else:

        content = report.encode("utf-8")

        media_type = "text/markdown"

    filename = f"risk_report_{report_id}.{format}"

    # 6. Return the downloadable file
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )