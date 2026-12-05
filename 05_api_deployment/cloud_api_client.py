
import os
import json
import time

from pathlib import Path
from dotenv import load_dotenv
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

# 1. Load project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

API_URL = os.environ["FINANCIAL_API_URL"].rstrip("/")
API_TOKEN = os.environ["FINANCIAL_API_TOKEN"]

REQUEST_TIMEOUT = 150


# 2. Send an authenticated request to the cloud agent
def ask_agent(question: str) -> dict:

    payload = {
        "question": question
    }

    request = Request(
        f"{API_URL}/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_TOKEN}",
        },
        method="POST",
    )

    with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        return json.load(response)


# 3. Display the agent response
def display_result(result: dict):

    print("\n--- Agent Answer ---\n")
    print(result["answer"])

    print("\n--- Execution Information ---")
    print("Request ID:", result.get("request_id"))
    print("Specialist executions:", result.get("specialist_executions"))
    print("Server execution time:",
          result.get("execution_time_seconds"), "seconds")

    print("\n--- Specialist Workflow ---")

    for index, item in enumerate(
        result.get("specialist_results", []),
        start=1,
    ):
        print(f"{index}. {item['agent'].upper()}")
        print(f"   Task: {item['task']}")


# 4. Start the interactive client
def main():

    print("Financial AI Agent - Azure Cloud")
    print(f"Endpoint: {API_URL}")
    print("Type 'exit' to quit.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Goodbye.")
            break

        if not question:
            continue

        start = time.perf_counter()

        try:
            print("\nCalling Azure Financial Agent...")

            result = ask_agent(question)

            display_result(result)

            elapsed = time.perf_counter() - start

            print(f"\nTotal response time: {elapsed:.2f}s")

        except HTTPError as error:
            print(f"HTTP error: {error.code}")
            print(error.read().decode())

        except URLError as error:
            print(f"Connection error: {error.reason}")

        except TimeoutError:
            print("The request timed out.")


if __name__ == "__main__":
    main()
