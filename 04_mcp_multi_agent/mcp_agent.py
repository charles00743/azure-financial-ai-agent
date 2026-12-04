
import os
import asyncio
from uuid import uuid4

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.mcp import MCPAdapter

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from langgraph.graph import (
    StateGraph,
    MessagesState,
    START,
    END
)

from langgraph.prebuilt import (
    ToolNode,
    tools_condition
)

from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

# 1. Configure MCP server endpoint
SERVER_URL = "http://127.0.0.1:8000/mcp"

# 2. Initialize Azure OpenAI model
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0
)

# 3. Define system instructions
system_prompt = SystemMessage(
    content=(
        "You are a financial AI assistant. "
        "Use available MCP tools for numerical calculations. "
        "Do not invent missing parameters. "
        "Ask for clarification when necessary. "
        "Do not calculate unless explicitly requested. "
        "Explain calculation results clearly."
    )
)


# 4. Initialize MCP adapter and agent
async def main():

    async with MCPAdapter(SERVER_URL) as adapter:

        # Discover remote MCP tools
        tools = await adapter.list_tools()

        print("\n--- Discovered MCP Tools ---")

        for tool in tools:
            print("Tool:", tool.name)
            print("Description:", tool.description)

        # Bind discovered tools to the model
        llm_with_tools = llm.bind_tools(tools)

        # Define asynchronous model node
        async def call_model(state: MessagesState):

            print("\n[Node] LLM")

            messages = [
                system_prompt
            ] + state["messages"]

            response = await llm_with_tools.ainvoke(
                messages
            )

            for call in response.tool_calls:

                print("[Tool requested]", call["name"])
                print("[Arguments]", call["args"])

            return {"messages": [response]}

        # Build LangGraph workflow
        workflow = StateGraph(MessagesState)

        workflow.add_node("llm", call_model)

        workflow.add_node("tools", ToolNode(tools))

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

        # Compile graph with conversation memory
        graph = workflow.compile(
            checkpointer=InMemorySaver()
        )

        config = {
            "configurable": {
                "thread_id": str(uuid4())
            },
            "recursion_limit": 30
        }

        print("\nMCP Financial Agent is ready.")

        # Interactive conversation loop
        while True:

            question = input("\nUser: ").strip()

            if question.lower() == "exit":
                break

            if question.lower() == "reset":

                config["configurable"]["thread_id"] = (
                    str(uuid4())
                )

                print("Conversation reset.")

                continue

            if not question:
                continue

            result = await graph.ainvoke(
                {
                    "messages": [
                        HumanMessage(content=question)
                    ]
                },
                config=config
            )

            print(
                "\nAgent:",
                result["messages"][-1].content
            )

    print("\nMCP connection closed.")


# 5. Start asynchronous application
if __name__ == "__main__":

    asyncio.run(main())
