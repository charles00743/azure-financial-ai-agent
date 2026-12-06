import os
import sys
import secrets

from pathlib import Path
from typing import Literal
from uuid import UUID

from dotenv import load_dotenv
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    ValidationError,
)

from fastapi import (
    Depends,
    Header,
    HTTPException,
    Response,
)


# 1. Configure project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

sys.path.insert(
    0,
    str(PROJECT_ROOT / "06_application"),
)


# 2. Reuse existing API and optimized modules
from download_api import app

from guarded_agent import run_guarded_agent

from professional_report import (
    generate_markdown,
    generate_pdf,
)

from report_repository import ReportRepository


# 3. Initialize persistent report storage
repository = ReportRepository()

API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]

if not API_TOKEN:

    raise RuntimeError("API token is missing.")

app.title = "Financial Risk AI Agent v4"


# 4. Define validated request models
class CalculationRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    question: str = Field(
        min_length=1,
        max_length=10000,
    )


class DecisionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    approved: StrictBool


# 5. Protect API endpoints
def authenticate(
    authorization: str | None = Header(default=None),
):

    expected = f"Bearer {API_TOKEN}"

    if (
        authorization is None
        or not secrets.compare_digest(
            authorization.encode(),
            expected.encode(),
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )


# 6. Run validated calculations
def calculate(question):

    try:

        return run_guarded_agent(question)

    except ValidationError:

        raise HTTPException(
            status_code=422,
            detail="Invalid financial parameters.",
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Financial calculation failed.",
        )


# 7. Deterministic calculation endpoint
@app.post(
    "/v4/calculate",
    dependencies=[Depends(authenticate)],
)
def calculate_financial_metrics(
    request: CalculationRequest,
):

    return calculate(request.question)


# 8. Create a pending professional report
@app.post(
    "/v4/reports",
    dependencies=[Depends(authenticate)],
)
def create_report(
    request: CalculationRequest,
):

    response = calculate(
        request.question
    )

    result = response["result"]

    if result["status"] != "success":

        raise HTTPException(
            status_code=422,
            detail=response["answer"],
        )

    if result["task"] not in [
        "var", "es", "var_es"
    ]:

        raise HTTPException(
            status_code=422,
            detail="Only portfolio risk reports are supported.",
        )

    report_id = repository.create_report(
        result
    )

    return {
        "report_id": report_id,
        "status": "pending",
        "report": generate_markdown(result),
    }


# 9. List pending reports
@app.get(
    "/v4/reports/pending",
    dependencies=[Depends(authenticate)],
)
def list_pending_reports():

    return repository.list_pending()


# 10. Retrieve a report
@app.get(
    "/v4/reports/{report_id}",
    dependencies=[Depends(authenticate)],
)
def get_report(report_id: UUID):

    report = repository.get_report(
        str(report_id)
    )

    if report is None:

        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    return {
        "report_id": str(report_id),
        "status": report["status"],
        "report": generate_markdown(
            report["result"]
        ),
    }


# 11. Approve or reject a report
@app.post(
    "/v4/reports/{report_id}/decision",
    dependencies=[Depends(authenticate)],
)
def decide_report(
    report_id: UUID,
    request: DecisionRequest,
):

    if repository.get_report(
        str(report_id)
    ) is None:

        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    try:

        status = repository.decide(
            str(report_id),
            request.approved,
        )

    except ValueError:

        raise HTTPException(
            status_code=409,
            detail="Report already decided.",
        )

    return {
        "report_id": str(report_id),
        "status": status,
    }


# 12. Download approved reports only
@app.get(
    "/v4/reports/{report_id}/download",
    dependencies=[Depends(authenticate)],
)
def download_professional_report(
    report_id: UUID,
    format: Literal["pdf", "md"] = "pdf",
):

    report = repository.get_report(
        str(report_id)
    )

    if report is None:

        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    if report["status"] != "approved":

        raise HTTPException(
            status_code=403,
            detail="Report has not been approved.",
        )

    result = report["result"]

    if format == "pdf":

        content = generate_pdf(result)

        media_type = "application/pdf"

    else:

        content = generate_markdown(
            result
        ).encode("utf-8")

        media_type = "text/markdown"

    filename = f"risk_report_{report_id}.{format}"

    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )