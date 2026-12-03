
from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# 1. Define State
class State(TypedDict):
    number: float


# 2. Define Nodes
def add_ten(state: State):
    print("Add ten")
    return {"number": state["number"] + 10}


def multiply_two(state: State):
    print("Multiply by two")
    return {"number": state["number"] * 2}


def divide_two(state: State):
    print("Divide by two")
    return {"number": state["number"] / 2}


# 3. Define routing function
def route(state: State):
    if state["number"] > 20:
        return "multiply_two"
    else:
        return "divide_two"


# 4. Create workflow
workflow = StateGraph(State)

workflow.add_node("add_ten", add_ten)
workflow.add_node("multiply_two", multiply_two)
workflow.add_node("divide_two", divide_two)


# 5. Define edges
workflow.add_edge(START, "add_ten")

workflow.add_conditional_edges(
    "add_ten",
    route,
    {
        "multiply_two": "multiply_two",
        "divide_two": "divide_two"
    }
)

workflow.add_edge("multiply_two", END)
workflow.add_edge("divide_two", END)


# 6. Compile
graph = workflow.compile()


# 7. Execute
number = float(input("Enter a number: "))

result = graph.invoke({"number": number})

print("Final result:", result)
