
from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# 1. Define State
class State(TypedDict):
    number: int


# 2. Define Nodes
def add_ten(state: State):
    print("Node 1 input:", state["number"])

    return {
        "number": state["number"] + 10
    }


def multiply_two(state: State):
    print("Node 2 input:", state["number"])

    return {
        "number": state["number"] * 2
    }


# 3. Create Graph
workflow = StateGraph(State)


# 4. Register Nodes
workflow.add_node("add_ten", add_ten)
workflow.add_node("multiply_two", multiply_two)


# 5. Define Edges
workflow.add_edge(START, "add_ten")
workflow.add_edge("add_ten", "multiply_two")
workflow.add_edge("multiply_two", END)


# 6. Compile Graph
graph = workflow.compile()


# 7. Execute Graph
result = graph.invoke({
    "number": 5
})

print("Final result:", result)
