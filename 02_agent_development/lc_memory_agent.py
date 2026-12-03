
import os
from uuid import uuid4
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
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

# 2. Register tools
tools = [var_tool, es_tool, option_tool]

# 3. Initialize memory
memory = InMemorySaver()

# 4. Create agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are a quantitative financial risk analyst. "
        "Use tools for financial calculations. "
        "Do not invent missing parameters. "
        "Explain assumptions and results clearly."
    ),
    checkpointer=memory
)

# 5. Configure conversation
config = {
    "configurable": {
        "thread_id": str(uuid4())
    },
    "recursion_limit": 30
}

# 6. Conversation loop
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

    # 7. Execute agent
    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config=config
    )

    # 8. Print answer
    print("\nAgent:", response["messages"][-1].content)
