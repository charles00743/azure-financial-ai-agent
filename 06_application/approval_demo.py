
import chainlit as cl


@cl.on_chat_start
async def start():

    await cl.Message(
        content="# Human-in-the-loop Demo"
    ).send()


@cl.on_message
async def main(message: cl.Message):

    # 1. Display a demonstration report
    await cl.Message(
        content=(
            "### Draft Financial Risk Report\n\n"
            "- Portfolio value: EUR 1,000,000\n"
            "- Daily volatility: 2%\n"
            "- Confidence level: 99%\n"
            "- VaR: EUR 46,526.96\n"
            "- ES: EUR 53,304.28"
        )
    ).send()

    # 2. Request human approval
    decision = await cl.AskActionMessage(
        content="Do you approve saving this report?",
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

    # 3. Handle the human decision
    if decision is None:

        await cl.Message(
            content="Approval timed out. Report not saved."
        ).send()

    elif decision.get("payload", {}).get("approved") is True:

        await cl.Message(
            content="Report approved."
        ).send()

    else:

        await cl.Message(
            content="Report rejected."
        ).send()
