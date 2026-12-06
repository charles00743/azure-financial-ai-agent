
import asyncio

import chainlit as cl


@cl.on_chat_start
async def start():

    await cl.Message(
        content="# Agent Workflow Visualization Demo"
    ).send()


@cl.on_message
async def main(message: cl.Message):

    # 1. Create the parent workflow step
    async with cl.Step(
        name="Supervisor Agent",
        type="run",
    ) as supervisor:

        supervisor.input = message.content

        # 2. Create the regulatory specialist step
        async with cl.Step(
            name="Regulatory Agent",
            type="tool",
        ) as regulatory:

            regulatory.input = (
                "Retrieve the Basel ES confidence level."
            )

            await asyncio.sleep(2)

            regulatory.output = "97.5%"

        # 3. Create the risk specialist step
        async with cl.Step(
            name="Risk Agent",
            type="tool",
        ) as risk:

            risk.input = (
                "Calculate one-day Expected Shortfall."
            )

            await asyncio.sleep(2)

            risk.output = "EUR 46,756.06"

        supervisor.output = (
            "Both specialist agents completed."
        )

    # 4. Display the final answer
    await cl.Message(
        content=(
            "### Financial Risk Analysis\n\n"
            "- Confidence level: 97.5%\n"
            "- Expected Shortfall: EUR 46,756.06"
        )
    ).send()

