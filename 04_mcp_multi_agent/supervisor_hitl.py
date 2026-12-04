
import asyncio

from pathlib import Path
from typing import TypedDict
from uuid import uuid4

from langchain.mcp import MCPAdapter

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

from specialist_agents import (
    SERVER_URL,
    build_agents
)

from supervisor_agent import build_supervisor_graph


# 1. Configure report directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

REPORT_DIR = PROJECT_ROOT / "reports"


# 2. Define report workflow state
class ReportState(TypedDict):

    question: str
    report_id: str
    report: str
    approved: bool
    status: str
    report_path: str
    specialist_steps: int


# 3. Build the report approval workflow
def build_report_graph(supervisor_graph):

    # Execute the existing multi-agent system
    async def generate_report(state: ReportState):

        print("\n[Workflow] Generating report")

        result = await supervisor_graph.ainvoke(
            {
                "question": state["question"],
                "next_agent": "",
                "task": "",
                "results": [],
                "steps": 0,
                "final_answer": ""
            },
            config={"recursion_limit": 30}
        )

        return {
            "report": result["final_answer"],
            "specialist_steps": result["steps"]
        }

    # Request human approval
    def review_report(state: ReportState):

        decision = interrupt({
            "action": "Approve financial report",
            "report": state["report"]
        })

        return {
            "approved": decision is True
        }

    # Save the approved report locally
    def save_report(state: ReportState):

        print("\n[Workflow] Saving approved report")

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = REPORT_DIR / (
            f"risk_report_{state['report_id']}.md"
        )

        content = (
            "# Financial Risk Report\n\n"
            "Human-approved educational report.\n\n"
            f"## Request\n\n{state['question']}\n\n"
            f"## Analysis\n\n{state['report']}\n\n"
            "## Disclaimer\n\n"
            "This report is for educational purposes only."
        )

        file_path.write_text(
            content,
            encoding="utf-8"
        )

        return {
            "status": "Report saved successfully.",
            "report_path": str(file_path)
        }

    # Cancel report saving
    def reject_report(state: ReportState):

        print("\n[Workflow] Report rejected")

        return {
            "status": "Report rejected by reviewer.",
            "report_path": ""
        }

    # Route according to human decision
    def route_review(state: ReportState):

        if state["approved"]:
            return "save"

        return "reject"

    # Build workflow
    workflow = StateGraph(ReportState)

    workflow.add_node("generate", generate_report)
    workflow.add_node("review", review_report)
    workflow.add_node("save", save_report)
    workflow.add_node("reject", reject_report)

    workflow.add_edge(START, "generate")
    workflow.add_edge("generate", "review")

    workflow.add_conditional_edges(
        "review",
        route_review,
        {
            "save": "save",
            "reject": "reject"
        }
    )

    workflow.add_edge("save", END)
    workflow.add_edge("reject", END)

    return workflow.compile(
        checkpointer=InMemorySaver()
    )


# 4. Initialize the application
async def main():

    async with MCPAdapter(SERVER_URL) as adapter:

        tools = await adapter.list_tools()

        agents = build_agents(tools)

        supervisor_graph = build_supervisor_graph(
            agents
        )

        report_graph = build_report_graph(
            supervisor_graph
        )

        print("Financial Reporting Agent is ready.")

        while True:

            question = input("\nUser: ").strip()

            if question.lower() == "exit":
                break

            if not question:
                continue

            report_id = str(uuid4())

            config = {
                "configurable": {
                    "thread_id": report_id
                },
                "recursion_limit": 30
            }

            initial_state = {
                "question": question,
                "report_id": report_id,
                "report": "",
                "approved": False,
                "status": "Pending",
                "report_path": "",
                "specialist_steps": 0
            }

            # Generate report and pause for approval
            result = await report_graph.ainvoke(
                initial_state,
                config=config
            )

            # Handle human approval
            if result.get("__interrupt__"):

                request = (
                    result["__interrupt__"][0].value
                )

                print("\n--- Report Review ---")

                print(request["report"])

                while True:

                    answer = input(
                        "\nApprove report saving? (yes/no): "
                    ).strip().lower()

                    if answer in {"yes", "no"}:
                        break

                    print("Please enter yes or no.")

                approved = answer == "yes"

                # Resume the same workflow
                result = await report_graph.ainvoke(
                    Command(resume=approved),
                    config=config
                )

            print("\n--- Execution Summary ---")

            print("Approved:", result["approved"])
            print("Status:", result["status"])

            print(
                "Specialist executions:",
                result["specialist_steps"]
            )

            if result["report_path"]:

                print(
                    "Report path:",
                    result["report_path"]
                )

    print("\nMCP connection closed.")


# 5. Start application
if __name__ == "__main__":

    asyncio.run(main())
