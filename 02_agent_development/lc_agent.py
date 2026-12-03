
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from lc_tools import var_tool

load_dotenv()

# 1. Initialize LLM
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0
)

# 2. Create Agent
agent = create_agent(
    model=llm,
    tools=[var_tool],
    system_prompt=(
        "You are a quantitative financial risk analyst. "
        "Use tools for financial calculations. "
        "Do not invent missing parameters."
    )
)

# 3. User question
question = input("User: ")

# 4. Execute Agent
response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": question
        }
    ]
})

# 5. Final answer
print("\nAgent:", response["messages"][-1].content)

# 6. Inspect all messages
print("\n--- Agent Messages ---")

for message in response["messages"]:
    print("\nType:", type(message).__name__)
    print(message)
