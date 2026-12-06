
import chainlit as cl


# 1. Initialize a new chat session
@cl.on_chat_start
async def start():

    await cl.Message(
        content=(
            "# Financial AI Agent\n\n"
            "Welcome to the financial AI assistant.\n\n"
            "This is the first Chainlit demonstration."
        )
    ).send()


# 2. Handle incoming user messages
@cl.on_message
async def main(message: cl.Message):

    # Retrieve the user input
    user_input = message.content

    # Generate a demonstration response
    response = f"You asked: {user_input}"

    # Send the response to the chat interface
    await cl.Message(
        content=response
    ).send()
