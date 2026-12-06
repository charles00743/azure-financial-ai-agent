import os
import json

from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from token_tracker import TokenTracker


# 1. Load Azure OpenAI configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


# 2. Create the language model
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0,
)


# 3. Initialize the token tracker
tracker = TokenTracker()


# 4. Invoke the model with a callback
response = llm.invoke(
    "Explain Value at Risk in three sentences.",
    config={
        "callbacks": [tracker]
    },
)


# 5. Display the answer
print("\n--- Model Answer ---")

print(response.content)


# 6. Display raw token usage
print("\n--- Raw Usage Metadata ---")

print(response.usage_metadata)


# 7. Display aggregated token usage
print("\n--- Token Usage Summary ---")

print(
    json.dumps(
        tracker.summary(),
        indent=4,
    )
)