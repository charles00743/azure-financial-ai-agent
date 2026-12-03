
import os
import json
from statistics import NormalDist
from dotenv import load_dotenv
from openai import OpenAI

# 1. 初始化模型客户端
load_dotenv()

client = OpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"]
)

deployment = os.environ["AZURE_OPENAI_DEPLOYMENT"]


# 2. 定义金融计算函数
def calculate_var(portfolio_value, volatility, confidence):
    if portfolio_value < 0 or volatility < 0:
        raise ValueError("Invalid portfolio value or volatility")

    if not 0.5 < confidence < 1:
        raise ValueError("Invalid confidence level")

    z = NormalDist().inv_cdf(confidence)
    var = portfolio_value * volatility * z

    return round(var, 2)


# 3. 向 LLM 注册工具
tools = [
    {
        "type": "function",
        "name": "calculate_var",
        "description": (
            "Calculate one-day parametric VaR "
            "assuming normally distributed returns "
            "and zero daily mean return."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "portfolio_value": {
                    "type": "number",
                    "description": "Portfolio value in EUR"
                },
                "volatility": {
                    "type": "number",
                    "description": "Daily volatility as a decimal"
                },
                "confidence": {
                    "type": "number",
                    "description": "Confidence level as a decimal"
                }
            },
            "required": [
                "portfolio_value",
                "volatility",
                "confidence"
            ],
            "additionalProperties": False
        },
        "strict": True
    }
]


# 4. 接收用户问题
question = input("User: ")

instructions = (
    "You are a quantitative financial risk analyst. "
    "Use the available tool for VaR calculations. "
    "Do not invent missing parameters."
)


# 5. 第一次调用 LLM
response = client.responses.create(
    model=deployment,
    instructions=instructions,
    input=question,
    tools=tools
)


# 6. 检查模型是否要求调用函数
tool_outputs = []

for item in response.output:

    if item.type == "function_call":

        print("\nTool selected:", item.name)

        arguments = json.loads(item.arguments)

        print("Arguments:", arguments)

        if item.name == "calculate_var":

            result = calculate_var(**arguments)

            print("Python result:", result)

            tool_outputs.append({
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps({"var_eur": result})
            })


# 7. 将计算结果返回给 LLM
if tool_outputs:

    response = client.responses.create(
        model=deployment,
        instructions=instructions,
        previous_response_id=response.id,
        input=tool_outputs,
        max_output_tokens=800
    )


# 8. 输出最终答案
print("\nAgent:", response.output_text)
