
from typing import TypedDict
from uuid import uuid4

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.types import (
    interrupt,
    Command
)

from langgraph.checkpoint.memory import InMemorySaver


# 1. Define workflow state
class State(TypedDict):

    report: str
    approved: bool
    status: str


# 2. Generate a simulated financial risk report
def generate_report(state: State):

    print("[Node] Generate report")

    report = (
        "Daily Market Risk Report\n"
        "Portfolio Value: EUR 1,000,000\n"
        "99% VaR: EUR 46,526.96\n"
        "99% ES: EUR 53,304.28"
    )

    return {"report": report}


# 3. Request human approval
def review_report(state: State):

    decision = interrupt({
        "action": "Approve financial risk report",
        "report": state["report"]
    })

    return {
        "approved": decision is True
    }


# 4. Simulate report publication
def publish_report(state: State):

    print("[Node] Publish report")

    return {
        "status": "Report publication simulated."
    }


# 5. Cancel report publication
def reject_report(state: State):

    print("[Node] Reject report")

    return {
        "status": "Report publication cancelled."
    }


# 6. Route based on human decision
def route_review(state: State):

    if state["approved"]:
        return "publish"

    return "reject"


# 7. Build workflow
workflow = StateGraph(State)

workflow.add_node("generate", generate_report)

workflow.add_node("review", review_report)

workflow.add_node("publish", publish_report)

workflow.add_node("reject", reject_report)

workflow.add_edge(START, "generate")

workflow.add_edge("generate", "review")

workflow.add_conditional_edges(
    "review",
    route_review,
    {
        "publish": "publish",
        "reject": "reject"
    }
)

workflow.add_edge("publish", END)

workflow.add_edge("reject", END)


# 8. Compile workflow with checkpointing
memory = InMemorySaver()

graph = workflow.compile(
    checkpointer=memory
)


# 9. Execute workflow
if __name__ == "__main__":

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    initial_state = {
        "report": "",
        "approved": False,
        "status": "Pending"
    }

    result = graph.invoke(
        initial_state,
        config=config
    )

    # Check whether the graph is interrupted
    if "__interrupt__" in result:

        print("\n--- Human Approval Required ---")

        request = result["__interrupt__"][0].value

        print("Action:", request["action"])
        print("\n" + request["report"])

        # Collect a valid human decision
        while True:

            answer = input(
                "\nApprove publication? (yes/no): "
            ).strip().lower()

            if answer in {"yes", "no"}:
                break

            print("Please enter yes or no.")

        approved = answer == "yes"

        # Resume the interrupted workflow
        result = graph.invoke(
            Command(resume=approved),
            config=config
        )

    print("\n--- Final State ---")

    print("Approved:", result["approved"])
    print("Status:", result["status"])
