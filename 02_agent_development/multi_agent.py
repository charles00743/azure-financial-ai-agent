
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from tools import tools, tool_registry

load_dotenv()

client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

deployment = os.environ["AZURE_OPENAI_DEPLOYMENT"]

instructions = (
    "You are a quantitative financial risk analyst. "
    "Use tools for financial calculations. "
    "Do not invent missing parameters. "
    "Explain assumptions and results clearly."
)

previous_response_id = None
total_tokens = 0

MAX_ITERATIONS = 10

# Conversation Loop
while True:

    question = input("\nUser: ").strip()

    if question.lower() == "exit":
        break

    if question.lower() == "reset":
        previous_response_id = None
        print("Conversation reset.")
        continue

    if not question:
        continue

    response = client.responses.create(
        model=deployment,
        instructions=instructions,
        input=question,
        previous_response_id=previous_response_id,
        tools=tools,
        store=True
    )

    total_tokens += response.usage.total_tokens

    # Agent Loop
    for iteration in range(MAX_ITERATIONS):

        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # No tool calls: final response
        if not tool_calls:
            print("\nAgent:", response.output_text)
            break

        tool_outputs = []

        for item in tool_calls:

            try:
                arguments = json.loads(item.arguments)

                print("\nTool:", item.name)
                print("Arguments:", arguments)

                result = tool_registry[item.name](**arguments)

                print("Result:", result)

                output = {"result": result}

            except Exception as e:
                output = {"error": str(e)}

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps(output)
            })

        response = client.responses.create(
            model=deployment,
            instructions=instructions,
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
            store=True
        )

        total_tokens += response.usage.total_tokens

    else:
        print("Agent stopped: maximum iterations reached.")
        previous_response_id = None
        continue

    previous_response_id = response.id

    print("\nSession tokens:", total_tokens)
