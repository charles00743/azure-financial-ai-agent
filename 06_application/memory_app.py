
import time

import chainlit as cl
import httpx

from azure_api_client import ask_agent
from conversation_memory import (
    add_turn,
    build_contextual_question,
)


# 1. Initialize conversation memory
@cl.on_chat_start
async def start():

    cl.user_session.set("history", [])

    await cl.Message(
        content=(
            "# Financial Risk AI Agent\n\n"
            "Conversation memory is enabled.\n\n"
            "You can provide portfolio parameters "
            "and ask follow-up questions.\n\n"
            "Type `/reset` to clear conversation memory."
        )
    ).send()


# 2. Process incoming messages
@cl.on_message
async def main(message: cl.Message):

    question = message.content.strip()

    if not question:
        return

    # 3. Handle the memory reset command
    if question.lower() == "/reset":

        cl.user_session.set("history", [])

        await cl.Message(
            content="Conversation memory cleared."
        ).send()

        return

    # 4. Retrieve session-specific history
    history = cl.user_session.get("history", [])

    # 5. Build the contextual request
    contextual_question = build_contextual_question(
        history,
        question,
    )

    # Respect the existing API input length limit
    if len(contextual_question) > 10000:

        await cl.Message(
            content=(
                "The request is too long. "
                "Please shorten your question "
                "or use /reset."
            )
        ).send()

        return

    start_time = time.perf_counter()

    msg = cl.Message(
        content="Analyzing your request..."
    )

    await msg.send()

    try:

        # 6. Call the Azure agent
        result = await ask_agent(
            contextual_question
        )

        answer = result["answer"]

        # 7. Save the successful conversation turn
        history = add_turn(
            history,
            question,
            answer,
        )

        cl.user_session.set(
            "history",
            history,
        )

        elapsed = time.perf_counter() - start_time

        # 8. Display the answer and memory status
        msg.content = (
            f"{answer}\n\n"
            "---\n"
            "### Execution Information\n\n"
            f"- Specialist executions: "
            f"{result.get('specialist_executions', 0)}\n"
            f"- Server execution time: "
            f"{result.get('execution_time_seconds', 0):.2f}s\n"
            f"- Total response time: {elapsed:.2f}s\n"
            f"- Stored conversation turns: "
            f"{len(history) // 2}/5"
        )

        await msg.update()

    # 9. Handle network and API errors
    except httpx.HTTPStatusError as error:

        msg.content = (
            f"Azure API error: "
            f"HTTP {error.response.status_code}"
        )

        await msg.update()

    except httpx.TimeoutException:

        msg.content = "The Azure request timed out."

        await msg.update()

    except httpx.RequestError:

        msg.content = "Unable to connect to Azure."

        await msg.update()

    except Exception:

        msg.content = "An unexpected error occurred."

        await msg.update()
