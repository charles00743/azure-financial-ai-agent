
import asyncio

import chainlit as cl
import httpx

from streaming_client import stream_agent

from conversation_memory import (
    add_turn,
    build_contextual_question,
)

from workflow_visualizer import WorkflowVisualizer


# 1. Initialize a new chat session
@cl.on_chat_start
async def start():

    cl.user_session.set("history", [])

    await cl.Message(
        content=(
            "# Financial Risk AI Agent\n\n"
            "Available features:\n\n"
            "- Real-time agent streaming\n"
            "- Multi-agent workflow visualization\n"
            "- Conversation memory\n"
            "- Quantitative financial analysis\n"
            "- Regulatory document retrieval\n\n"
            "Type `/reset` to clear memory."
        )
    ).send()


# 2. Handle incoming user messages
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

    # 3. Initialize the workflow visualizer
    visualizer = WorkflowVisualizer()

    await visualizer.start()

    answer_message = None
    final_result = None
    completed = False
    failure_reason = None

    try:

        # 4. Process real streaming events
        async for event in stream_agent(
            contextual_question
        ):

            event_type = event["type"]

            if event_type == "status":

                await visualizer.status(
                    event["content"]
                )

            elif event_type == "agent_start":

                await visualizer.agent_start(
                    agent=event["agent"],
                    task=event.get("task", ""),
                )

            elif event_type == "agent_end":

                await visualizer.agent_end(
                    event["agent"]
                )

            elif event_type == "token":

                if answer_message is None:

                    answer_message = cl.Message(
                        content=""
                    )

                    await answer_message.send()

                await answer_message.stream_token(
                    event["content"]
                )

            elif event_type == "final":

                final_result = event

            elif event_type == "error":

                failure_reason = event["content"]

                break

            elif event_type == "done":

                completed = True

        # 5. Validate successful completion
        if (
            not completed
            or not final_result
            or failure_reason
        ):

            await visualizer.fail(
                failure_reason
                or "Workflow did not complete."
            )

            if answer_message is not None:

                answer_message.content += (
                    "\n\nWarning: This answer is incomplete."
                )

                await answer_message.update()

            return

        # 6. Attach real specialist results
        await visualizer.attach_results(
            final_result["specialist_results"]
        )

        await visualizer.finish(final_result)

        # 7. Update conversation memory
        answer = final_result["answer"]

        history = add_turn(
            history,
            question,
            answer,
        )

        cl.user_session.set("history", history)

        # 8. Display the authoritative final answer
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
            f"- Stored conversation turns: "
            f"{len(history) // 2}/5\n"
            f"- Request ID: "
            f"`{final_result['request_id']}`"
        )

        await answer_message.update()

    # 9. Handle API and network errors
    except httpx.HTTPStatusError as error:

        failure_reason = (
            f"HTTP error: {error.response.status_code}"
        )

        await visualizer.fail(failure_reason)

    except httpx.TimeoutException:

        failure_reason = "Streaming request timed out."

        await visualizer.fail(failure_reason)

    except asyncio.CancelledError:

        failure_reason = "Execution cancelled."

        await visualizer.fail(failure_reason)

        raise

    except Exception:

        failure_reason = "Workflow execution failed."

        await visualizer.fail(failure_reason)

    finally:

        if failure_reason and answer_message is not None:

            if "Warning: This answer is incomplete." not in (
                answer_message.content
            ):

                answer_message.content += (
                    "\n\nWarning: This answer is incomplete."
                )

            await answer_message.update()

