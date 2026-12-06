
import json

import chainlit as cl
import httpx


STREAM_URL = "http://127.0.0.1:8004/stream"


# 1. Initialize the chat interface
@cl.on_chat_start
async def start():

    await cl.Message(
        content=(
            "# Financial Agent Streaming Demo\n\n"
            "Send any message to test workflow streaming."
        )
    ).send()


# 2. Process incoming messages
@cl.on_message
async def main(message: cl.Message):

    msg = cl.Message(content="")
    completed = False

    await msg.send()

    try:

        # 3. Open an asynchronous streaming connection
        async with httpx.AsyncClient(
            timeout=30
        ) as client:

            async with client.stream(
                "GET",
                STREAM_URL,
            ) as response:

                response.raise_for_status()

                # 4. Consume events as they arrive
                async for line in response.aiter_lines():

                    if not line.strip():
                        continue

                    event = json.loads(line)

                    event_type = event["type"]

                    # 5. Display workflow status
                    if event_type == "status":

                        await msg.stream_token(
                            f"- {event['content']}\n"
                        )

                    # 6. Display the result
                    elif event_type == "answer":

                        await msg.stream_token(
                            f"\n**{event['content']}**\n"
                        )

                    # 7. Handle completion
                    elif event_type == "done":

                        completed = True

                        await msg.stream_token(
                            "\nWorkflow completed."
                        )

        if not completed:
            await msg.stream_token(
                "\nThe stream ended unexpectedly."
            )

    except (httpx.HTTPError, ValueError):

        await msg.stream_token(
            "\nUnable to complete the streaming request."
        )

    finally:

        await msg.update()
