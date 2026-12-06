
import time

import chainlit as cl
import httpx

from streaming_client import stream_agent

from conversation_memory import (
    add_turn,
    build_contextual_question,
)


# 1. Initialize the session
@cl.on_chat_start
async def start():

    cl.user_session.set("history", [])

    await cl.Message(
        content=(
            "# Financial Risk AI Agent\n\n"
            "Real-time workflow streaming is enabled.\n\n"
            "Conversation memory is enabled.\n\n"
            "Type `/reset` to clear memory."
        )
    ).send()


# 2. Process incoming messages
@cl.on_message
async def main(message: cl.Message):

    question = message.content.strip()

    if not question:
        return

    if question.lower() == "/reset":

        cl.user_session.set("history", [])

        await cl.Message(
            content="Conversation memory cleared."
        ).send()

        return

    history = cl.user_session.get("history", [])

    contextual_question = build_contextual_question(
        history,
        question,
    )

    if len(contextual_question) > 10000:

        await cl.Message(
            content="The request exceeds the API length limit."
        ).send()

        return

    start_time = time.perf_counter()

    workflow = cl.Message(
        content="### Agent Execution\n\n"
    )

    await workflow.send()

    answer_message = None
    final_result = None
    completed = False
    failed = False

    try:

        # 3. Consume live workflow events
        async for event in stream_agent(
            contextual_question
        ):

            event_type = event["type"]

            # 4. Display status updates
            if event_type == "status":

                await workflow.stream_token(
                    f"- {event['content']}\n"
                )

            # 5. Display specialist execution
            elif event_type == "agent_start":

                agent = event["agent"].upper()

                await workflow.stream_token(
                    f"- **{agent} Agent started**\n"
                )

            elif event_type == "agent_end":

                agent = event["agent"].upper()

                await workflow.stream_token(
                    f"- {agent} Agent completed\n"
                )

            # 6. Stream the final answer
            elif event_type == "token":

                if answer_message is None:

                    await workflow.update()

                    answer_message = cl.Message(
                        content=""
                    )

                    await answer_message.send()

                await answer_message.stream_token(
                    event["content"]
                )

            # 7. Capture the authoritative result
            elif event_type == "final":

                final_result = event

            # 8. Handle execution errors
            elif event_type == "error":

                failed = True

                await workflow.stream_token(
                    f"\nError: {event['content']}\n"
                )

            elif event_type == "done":

                completed = True

        # 9. Finalize the answer and save memory
        if completed and not failed and final_result:

            answer = final_result["answer"]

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

            if answer_message is None:

                answer_message = cl.Message(content="")

                await answer_message.send()

            answer_message.content = (
                f"{answer}\n\n"
                "---\n"
                "### Execution Information\n\n"
                f"- Specialist executions: "
                f"{final_result['specialist_executions']}\n"
                f"- Server execution time: "
                f"{final_result['execution_time_seconds']:.2f}s\n"
                f"- Total response time: {elapsed:.2f}s\n"
                f"- Stored turns: {len(history) // 2}/5"
            )

        else:

            await workflow.stream_token(
                "\nThe workflow did not complete successfully."
            )

    except httpx.HTTPStatusError as error:

        await workflow.stream_token(
            f"\nHTTP error: {error.response.status_code}"
        )

    except httpx.TimeoutException:

        await workflow.stream_token(
            "\nThe streaming request timed out."
        )

    except (httpx.RequestError, ValueError):

        await workflow.stream_token(
            "\nUnable to complete the streaming request."
        )

    finally:

        await workflow.update()

        if answer_message is not None:

            await answer_message.update()
