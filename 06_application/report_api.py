
import asyncio
import logging
from uuid import uuid4, UUID

from fastapi import Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from langgraph.types import Command

from streaming_api import app, verify_token
from streaming_agent import stream_financial_agent
from report_workflow import report_graph


logger = logging.getLogger(__name__)

# Prevent concurrent decisions in this single-process prototype
decision_lock = asyncio.Lock()


# 1. Define request schemas
class ReportRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    question: str = Field(
        min_length=1,
        max_length=10000,
    )


class DecisionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    thread_id: UUID
    approved: StrictBool


# 2. Generate a report and pause for approval
@app.post("/reports/generate")
async def generate_report(
    request: ReportRequest,
    authorization: str | None = Header(default=None),
):

    verify_token(authorization)

    report_id = str(uuid4())

    final_result = None

    try:

        async with asyncio.timeout(120):

            async for event in stream_financial_agent(
                request.question
            ):

                if event["type"] == "final":
                    final_result = event

    except TimeoutError:

        raise HTTPException(
            status_code=504,
            detail="Report generation timed out.",
        )

    except Exception:

        logger.exception("Report generation failed.")

        raise HTTPException(
            status_code=500,
            detail="Report generation failed.",
        )

    if not final_result or not final_result.get("answer"):

        raise HTTPException(
            status_code=500,
            detail="Unable to generate report.",
        )

    report = (
        "# Financial Risk Report\n\n"
        f"Report ID: {report_id}\n\n"
        "## Request\n\n"
        f"{request.question}\n\n"
        "## Financial Analysis\n\n"
        f"{final_result['answer']}\n\n"
        "## Execution Information\n\n"
        f"Specialist executions: "
        f"{final_result['specialist_executions']}\n\n"
        "Educational prototype. Independent financial "
        "and regulatory verification is required.\n"
    )

    # 3. Initialize the approval graph
    config = {
        "configurable": {
            "thread_id": report_id,
        },
    }

    initial_state = {
        "report_id": report_id,
        "question": request.question,
        "report": report,
        "approved": False,
        "status": "pending",
        "report_path": "",
    }

    result = await report_graph.ainvoke(
        initial_state,
        config=config,
    )

    if not result.get("__interrupt__"):

        raise HTTPException(
            status_code=500,
            detail="Approval workflow failed to pause.",
        )

    return {
        "thread_id": report_id,
        "status": "pending",
        "report": report,
    }


# 4. Resume the workflow after human approval
@app.post("/reports/decision")
async def submit_decision(
    request: DecisionRequest,
    authorization: str | None = Header(default=None),
):

    verify_token(authorization)

    config = {
        "configurable": {
            "thread_id": str(request.thread_id),
        },
    }

    async with decision_lock:

        snapshot = await report_graph.aget_state(
            config
        )

        if not snapshot.values:

            raise HTTPException(
                status_code=404,
                detail="Report workflow not found.",
            )

        if (
            snapshot.values.get("status") != "pending"
            or "review" not in snapshot.next
        ):

            raise HTTPException(
                status_code=409,
                detail="Report is not awaiting approval.",
            )

        result = await report_graph.ainvoke(
            Command(resume=request.approved),
            config=config,
        )

    return {
        "thread_id": str(request.thread_id),
        "status": result["status"],
        "report_id": result["report_id"],
    }
