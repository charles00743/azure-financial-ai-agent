
import os
from uuid import uuid4
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langchain_core.messages import HumanMessage

from langgraph.graph import StateGraph, MessagesState
from langgraph.graph import START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver

from lc_tools import var_tool, es_tool, option_tool

load_dotenv()

# 1. Initialize LLM
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0
)

# 2. Bind tools
tools = [var_tool, es_tool, option_tool]

llm_with_tools = llm.bind_tools(tools)

system_prompt = SystemMessage(
    content=(
        "You are a quantitative financial risk analyst. "
        "Use tools for financial calculations. "
        "Do not invent missing parameters. "
        "Explain assumptions and results clearly."
    )
)


# 3. Define LLM Node
def call_model(state: MessagesState):

    print("\n[Node] LLM")

    messages = [system_prompt] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


# 4. Define Tool Node
tool_node = ToolNode(tools)


# 5. Create Graph
workflow = StateGraph(MessagesState)

workflow.add_node("llm", call_model)
workflow.add_node("tools", tool_node)


# 6. Define Edges
workflow.add_edge(START, "llm")

workflow.add_conditional_edges(
    "llm",
    tools_condition,
    {
        "tools": "tools",
        END: END
    }
)

workflow.add_edge("tools", "llm")


# 7. Compile with memory
memory = InMemorySaver()

graph = workflow.compile(
    checkpointer=memory
)

config = {
    "configurable": {
        "thread_id": str(uuid4())
    },
    "recursion_limit": 30
}


# 8. Conversation Loop
while True:

    question = input("\nUser: ").strip()

    if question.lower() == "exit":
        break

    if question.lower() == "reset":
        config["configurable"]["thread_id"] = str(uuid4())
        print("Conversation reset.")
        continue

    if not question:
        continue

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config=config
    )

    print("\nAgent:", result["messages"][-1].content)
