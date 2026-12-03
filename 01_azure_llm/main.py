import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. 加载环境变量
load_dotenv()

# 2. 创建 Azure OpenAI 客户端
client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

# 3. 向云端模型发送请求
response = client.responses.create(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    instructions="You are a quantitative financial risk analyst.",
    input="Explain the difference between VaR and Expected Shortfall.",
    max_output_tokens=500
)

# 4. 输出模型回答
print(response.output_text)
print("\n--- Token Usage ---")
print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
print("Total tokens:", response.usage.total_tokens)
print("Status:", response.status)