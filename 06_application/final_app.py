import httpx
import chainlit as cl

from uuid import UUID


# 1. Reuse the existing authentication
from authenticated_app import authenticate

from download_app import main as chat_handler

from final_client import (
    calculate,
    create_report,
    get_report,
    list_pending,
    decide_report,
    download_report,
)


# 2. Initialize the application
@cl.on_chat_start
async def start():

    cl.user_session.set("history", [])

    cl.user_session.set(
        "report_pending",
        False,
    )

    await cl.Message(
        content=(
            "# Financial Risk AI Agent v4\n\n"
            "Ask financial questions or use:\n\n"
            "- `/calc <question>`\n"
            "- `/report <question>`\n"
            "- `/pending`\n"
            "- `/review <report ID>`\n"
            "- `/download <report ID>`\n"
            "- `/reset`"
        )
    ).send()


# 3. Download approved report files
async def send_report_files(report_id):

    elements = []

    for file_format in ["pdf", "md"]:

        content = await download_report(
            report_id,
            file_format,
        )

        elements.append(
            cl.File(
                name=(
                    f"risk_report_"
                    f"{report_id}.{file_format}"
                ),
                content=content,
                display="inline",
            )
        )

    await cl.Message(
        content="Approved report files:",
        elements=elements,
    ).send()


# 4. Review a persisted report
async def review_report(report):

    report_id = report["report_id"]

    if report["status"] != "pending":

        await cl.Message(
            content=(
                f"Report status: "
                f"{report['status']}"
            )
        ).send()

        return

    await cl.Message(
        content=(
            f"Report ID: `{report_id}`\n\n"
            + report["report"]
        )
    ).send()

    decision = await cl.AskActionMessage(
        content="Approve this financial report?",
        actions=[
            cl.Action(
                name="approve",
                label="Approve",
                payload={"approved": True},
            ),
            cl.Action(
                name="reject",
                label="Reject",
                payload={"approved": False},
            ),
        ],
        timeout=120,
        raise_on_timeout=False,
    ).send()

    if decision is None:

        await cl.Message(
            content=(
                "Approval remains pending.\n\n"
                f"Resume with `/review {report_id}`."
            )
        ).send()

        return

    approved = (
        decision.get("payload", {})
        .get("approved")
        is True
    )

    result = await decide_report(
        report_id,
        approved,
    )

    await cl.Message(
        content=(
            f"Report status: "
            f"{result['status']}"
        )
    ).send()

    if approved:

        await send_report_files(
            report_id
        )


# 5. Process incoming messages
@cl.on_message
async def main(message: cl.Message):

    text = message.content.strip()

    command, _, argument = text.partition(" ")

    command = command.lower()

    argument = argument.strip()

    try:

        if cl.user_session.get("report_pending"):

            await cl.Message(
                content="Please complete the active report review."
            ).send()

            return

        if command == "/calc":

            if not argument:

                await cl.Message(
                    content="Usage: /calc <financial question>"
                ).send()

                return

            result = await calculate(
                argument
            )

            await cl.Message(
                content=result["answer"]
            ).send()

        elif command in ["/report", "/review"]:

            if not argument:

                await cl.Message(
                    content="A question or report ID is required."
                ).send()

                return

            cl.user_session.set(
                "report_pending", True
            )

            try:

                if command == "/report":

                    report = await create_report(
                        argument
                    )

                else:

                    report_id = str(
                        UUID(argument)
                    )

                    report = await get_report(
                        report_id
                    )

                await review_report(report)

            finally:

                cl.user_session.set(
                    "report_pending", False
                )

        elif command == "/pending":

            reports = await list_pending()

            lines = [
                "Pending reports:",
                "",
            ]

            for report in reports:

                lines.append(
                    f"- `/review "
                    f"{report['report_id']}`"
                )

            if not reports:

                lines.append(
                    "No pending reports."
                )

            await cl.Message(
                content="\n".join(lines)
            ).send()

        elif command == "/download":

            report_id = str(
                UUID(argument)
            )

            await send_report_files(
                report_id
            )

        else:

            # Reuse the existing streaming agent
            await chat_handler(message)

    except httpx.HTTPStatusError as error:

        status_code = error.response.status_code

        await cl.Message(
            content=(
                f"API request failed "
                f"(HTTP {status_code}). "
                "Check the input or report status."
            )
        ).send()

    except ValueError:

        await cl.Message(
            content="Invalid report ID or input."
        ).send()

    except Exception:

        await cl.Message(
            content=(
                "The request could not be completed. "
                "Please try again."
            )
        ).send()