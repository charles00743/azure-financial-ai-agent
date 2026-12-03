import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load environment variables
load_dotenv()

# 2. Initialize the Azure OpenAI client
client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

# 3. Send a request to the deployed cloud model
response = client.responses.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    instructions="You are a quantitative financial risk analyst.",
    input="Explain the difference between VaR and Expected Shortfall.",
    max_output_tokens=500
)

# 4. Display the model's response
print(response.output_text)

# 5. Display token usage and response status
print("\n--- Token Usage ---")
print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
print("Total tokens:", response.usage.total_tokens)
print("Status:", response.status)