
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


# 1. Configure API endpoint
API_URL = "http://127.0.0.1:8001/chat"


# 2. Send a question to the financial agent
def ask_agent(question: str):

    payload = json.dumps({
        "question": question
    }).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urlopen(request, timeout=130) as response:

        return json.load(response)


# 3. Start interactive client
if __name__ == "__main__":

    print("Financial AI API Client is ready.")

    while True:

        question = input("\nUser: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:

            result = ask_agent(question)

            print("\nAgent:", result["answer"])

            print(
                "\nSpecialist executions:",
                result["specialist_executions"]
            )

            print(
                "Execution time:",
                result["execution_time_seconds"],
                "seconds"
            )

            print(
                "Request ID:",
                result["request_id"]
            )

        except HTTPError as exc:

            print("HTTP error:", exc.code)
            print(exc.read().decode("utf-8"))

        except (URLError, TimeoutError) as exc:

            print("Connection error:", exc)
