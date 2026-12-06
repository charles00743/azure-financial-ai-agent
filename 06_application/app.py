
import time

import chainlit as cl
import httpx

from azure_api_client import ask_agent


# 1. Initialize the chat session
@cl.on_chat_start
async def start():

    await cl.Message(
        content=(
            "# Financial Risk AI Agent\n\n"
            "Connected to the Microsoft Azure backend.\n\n"
            "Available capabilities:\n\n"
            "- Value at Risk (VaR)\n"
            "- Expected Shortfall (ES)\n"
            "- Black-Scholes option pricing\n"
            "- Basel regulatory document retrieval\n"
            "- Multi-agent financial analysis\n\n"
            "Ask a financial question to get started."
        )
    ).send()


# 2. Process incoming messages
@cl.on_message
async def main(message: cl.Message):

    question = message.content.strip()

    if not question:
        return

    start_time = time.perf_counter()

    # 3. Display a processing message
    msg = cl.Message(
        content="Analyzing your request..."
    )

    await msg.send()

    try:

        # 4. Invoke the Azure financial agent
        result = await ask_agent(question)

        elapsed = time.perf_counter() - start_time

        answer = result["answer"]

        # 5. Extract execution information
        specialist_count = result.get(
            "specialist_executions", 0
        )

        server_time = result.get(
            "execution_time_seconds", 0
        )

        # 6. Format the final response
        msg.content = (
            f"{answer}\n\n"
            "---\n"
            "### Execution Information\n\n"
            f"- Specialist executions: {specialist_count}\n"
            f"- Server execution time: {server_time:.2f}s\n"
            f"- Total response time: {elapsed:.2f}s"
        )

        await msg.update()

    # 7. Handle HTTP errors
    except httpx.HTTPStatusError as error:

        status = error.response.status_code

        if status == 401:
            msg.content = "Authentication failed. Check the API token."

        elif status == 504:
            msg.content = "The Azure agent execution timed out."

        else:
            msg.content = f"Azure API error: HTTP {status}"

        await msg.update()

    # 8. Handle network timeouts
    except httpx.TimeoutException:

        msg.content = (
            "The request timed out. "
            "The Azure services may be experiencing a cold start."
        )

        await msg.update()

    # 9. Handle connection errors
    except httpx.RequestError:

        msg.content = (
            "Unable to connect to the Azure Financial API."
        )

        await msg.update()

    # 10. Handle unexpected errors
    except Exception:

        msg.content = "An unexpected application error occurred."

        await msg.update()
