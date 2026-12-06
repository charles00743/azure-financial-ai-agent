
import chainlit as cl
import httpx

from visualization_app import main as chat_handler
from conversation_memory import build_contextual_question

from report_client import (
    generate_report,
    submit_decision,
)

from download_client import download_report


# 1. Initialize the chat session
@cl.on_chat_start
async def start():

    cl.user_session.set("history", [])
    cl.user_session.set("report_pending", False)

    await cl.Message(
        content=(
            "# Financial Risk AI Agent\n\n"
            "- Real-time agent streaming\n"
            "- Agent workflow visualization\n"
            "- Conversation memory\n"
            "- Human approval for report saving\n"
            "- Markdown and PDF report downloads\n\n"
            "Commands:\n\n"
            "- `/reset` — Clear conversation memory\n"
            "- `/report your question` — Generate a report"
        )
    ).send()


# 2. Generate and review a financial report
async def handle_report(question: str):

    if cl.user_session.get("report_pending", False):

        await cl.Message(
            content="Another report is awaiting a decision."
        ).send()

        return

    cl.user_session.set("report_pending", True)

    try:

        history = cl.user_session.get("history", [])

        contextual_question = build_contextual_question(
            history,
            question,
        )

        if len(contextual_question) > 10000:

            await cl.Message(
                content="The report request is too long."
            ).send()

            return

        # 3. Generate the draft on the backend
        async with cl.Step(
            name="Generate Financial Risk Report",
            type="run",
        ) as step:

            step.input = question

            draft = await generate_report(
                contextual_question
            )

            step.output = (
                f"Report ID: {draft['thread_id']}\n"
                "Awaiting human approval."
            )

        # 4. Display the draft
        await cl.Message(
            content=draft["report"]
        ).send()

        # 5. Request human approval
        decision = await cl.AskActionMessage(
            content=(
                "Review the report above. "
                "Do you approve saving it?"
            ),
            actions=[
                cl.Action(
                    name="approve",
                    payload={"approved": True},
                    label="Approve",
                ),
                cl.Action(
                    name="reject",
                    payload={"approved": False},
                    label="Reject",
                ),
            ],
            timeout=120,
            raise_on_timeout=False,
        ).send()

        # 6. Default to rejection on timeout
        approved = (
            decision is not None
            and decision.get("payload", {}).get(
                "approved"
            ) is True
        )

        # 7. Resume the backend approval workflow
        result = await submit_decision(
            thread_id=draft["thread_id"],
            approved=approved,
        )

        # 8. Download the approved report
        if result["status"] == "approved":

            report_id = result["report_id"]

            content = (
                "### Report approved and saved\n\n"
                f"Report ID: `{report_id}`"
            )

            try:

                markdown_bytes = await download_report(
                    report_id,
                    "md",
                )

                pdf_bytes = await download_report(
                    report_id,
                    "pdf",
                )

                elements = [
                    cl.File(
                        name=f"risk_report_{report_id}.md",
                        content=markdown_bytes,
                        display="inline",
                    ),
                    cl.File(
                        name=f"risk_report_{report_id}.pdf",
                        content=pdf_bytes,
                        display="inline",
                    ),
                ]

                await cl.Message(
                    content=content,
                    elements=elements,
                ).send()

            except Exception:

                await cl.Message(
                    content=(
                        content
                        + "\n\nReport saved, but download failed."
                    )
                ).send()

        # 9. Handle rejected reports
        else:

            content = (
                "### Report rejected\n\n"
                "The report was not saved."
            )

            if decision is None:

                content += "\n\nApproval timed out."

            await cl.Message(
                content=content
            ).send()

    # 10. Handle API errors
    except httpx.HTTPStatusError as error:

        await cl.Message(
            content=(
                f"Report API error: "
                f"HTTP {error.response.status_code}"
            )
        ).send()

    except httpx.TimeoutException:

        await cl.Message(
            content=(
                "The report request timed out. "
                "The final backend state is unconfirmed."
            )
        ).send()

    except Exception:

        await cl.Message(
            content="Report workflow execution failed."
        ).send()

    finally:

        cl.user_session.set("report_pending", False)


# 11. Route normal chat and report requests
@cl.on_message
async def main(message: cl.Message):

    text = message.content.strip()

    if text.lower() == "/report":

        await cl.Message(
            content="Usage: `/report your financial question`"
        ).send()

        return

    if text.lower().startswith("/report "):

        question = text[len("/report "):].strip()

        await handle_report(question)

        return

    # Reuse the existing visualization application
    await chat_handler(message)
