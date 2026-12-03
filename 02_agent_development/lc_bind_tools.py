import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from lc_tools import var_tool

load_dotenv()

llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0
)

# 1. Bind tools
llm_with_tools = llm.bind_tools([var_tool])

# 2. Call LLM
response = llm_with_tools.invoke(
    "Calculate 99% VaR for a portfolio worth "
    "1 million euros with daily volatility of 2%."
)

# 3. Inspect response
print("Content:", response.content)
print("Tool calls:", response.tool_calls)

# 4. Execute selected tools
for call in response.tool_calls:
    print("Tool name:", call["name"])
    print("Arguments:", call["args"])

    result = var_tool.invoke(call["args"])

    print("Result:", result)