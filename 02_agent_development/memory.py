
import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. Initialize client
load_dotenv()

client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

deployment = os.environ["AZURE_OPENAI_DEPLOYMENT"]

instructions = (
    "You are a quantitative financial risk analyst. "
    "Remember the conversation context."
)

# 2. Initialize conversation memory
previous_response_id = None

print("Financial Risk Assistant")
print("Type 'exit' to quit.")
print("Type 'reset' to clear the conversation.")

# 3. Conversation loop
while True:

    question = input("\nUser: ").strip()

    if question.lower() == "exit":
        print("Goodbye!")
        break

    if question.lower() == "reset":
        previous_response_id = None
        print("Conversation reset.")
        continue

    if not question:
        continue

    # 4. Call LLM with conversation context
    response = client.responses.create(
        model=deployment,
        instructions=instructions,
        input=question,
        previous_response_id=previous_response_id,
        max_output_tokens=1000,
        store=True
    )

    # 5. Update conversation memory
    previous_response_id = response.id

    # 6. Print answer
    print("\nAgent:", response.output_text)

    # 7. Monitor token usage
    print("\n--- Token Usage ---")
    print("Input:", response.usage.input_tokens)
    print("Output:", response.usage.output_tokens)
    print("Total:", response.usage.total_tokens)
