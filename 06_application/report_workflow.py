
from pathlib import Path
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.memory import InMemorySaver


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_ROOT / "reports"


# 1. Define the workflow state
class ReportState(TypedDict):

    report_id: str
    question: str
    report: str
    approved: bool
    status: str
    report_path: str


# 2. Pause the workflow for human approval
def review_report(state: ReportState):

    decision = interrupt({
        "report_id": state["report_id"],
        "report": state["report"],
        "action": "Approve or reject report saving",
    })

    return {
        "approved": decision is True,
    }


# 3. Route according to the human decision
def route_decision(state: ReportState):

    if state["approved"]:
        return "save"

    return "reject"


# 4. Save an explicitly approved report
def save_report(state: ReportState):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path = (
        REPORT_DIR
        / f"risk_report_{state['report_id']}.md"
    )

    report_path.write_text(
        state["report"],
        encoding="utf-8",
    )

    return {
        "status": "approved",
        "report_path": str(report_path),
    }


# 5. Reject the report without saving it
def reject_report(state: ReportState):

    return {
        "status": "rejected",
        "report_path": "",
    }


# 6. Construct the approval workflow
def build_report_graph():

    builder = StateGraph(ReportState)

    builder.add_node("review", review_report)
    builder.add_node("save", save_report)
    builder.add_node("reject", reject_report)

    builder.add_edge(START, "review")

    builder.add_conditional_edges(
        "review",
        route_decision,
        {
            "save": "save",
            "reject": "reject",
        },
    )

    builder.add_edge("save", END)
    builder.add_edge("reject", END)

    return builder.compile(
        checkpointer=InMemorySaver()
    )


# 7. Keep the graph and its checkpointer available
report_graph = build_report_graph()
