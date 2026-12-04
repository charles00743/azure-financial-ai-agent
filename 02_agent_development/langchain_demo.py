import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


# 1. Load environment variables
load_dotenv()


# 2. Initialize the Azure OpenAI model using LangChain
llm = ChatOpenAI(
    model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    base_url=os.environ["AZURE_OPENAI_ENDPOINT"],
    temperature=0
)


# 3. Invoke the model with a financial risk question
response = llm.invoke(
    "Explain Value at Risk in three sentences."
)


# 4. Display the model's response
print(response.content)