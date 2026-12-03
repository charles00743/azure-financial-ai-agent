
# Azure Financial AI Agent

An end-to-end learning project focused on building and deploying
a financial AI agent using Azure OpenAI, LangChain, LangGraph,
and modern Generative AI technologies.

The project combines quantitative finance, financial risk management,
LLM-based reasoning, and automated tool execution.

## 1. Project Objectives

- Build an AI agent from scratch using the OpenAI Python SDK.
- Integrate large language models deployed on Microsoft Azure.
- Implement function calling and automated tool execution.
- Develop multi-turn conversation and memory management.
- Build custom agent workflows using LangChain and LangGraph.
- Integrate RAG and enterprise document retrieval.
- Deploy the application to Azure.

## 2. Technology Stack

### Currently Implemented

- Python
- Azure OpenAI
- Microsoft Foundry
- OpenAI Python SDK
- LangChain
- LangGraph
- JSON Schema
- Pydantic

### Planned

- Retrieval-Augmented Generation (RAG)
- Embeddings and Vector Search
- Azure AI Search
- Azure Blob Storage
- Model Context Protocol (MCP)
- FastAPI
- Docker
- Azure Container Apps

## 3. Learning Roadmap

| Day | Topic | Status |
| --- | --- | --- |
| 1 | Azure OpenAI and Function Calling | Completed |
| 2 | AI Agents, Memory, LangChain and LangGraph | Completed |
| 3 | RAG and Azure AI Search | Planned |
| 4 | MCP and Multi-Agent Systems | Planned |
| 5 | API Development and Azure Deployment | Planned |
| 6 | Financial AI Agent Integration | Planned |
| 7 | Evaluation and Documentation | Planned |

## 4. Implemented Features

### Azure OpenAI Integration

- Model deployment on Microsoft Foundry.
- Connection through the OpenAI Python SDK.
- Prompt engineering and API configuration.
- Token usage monitoring.
- Native function calling.

### AI Agent Development

- Automatic tool selection.
- Multiple financial calculation tools.
- Iterative agent execution loop.
- Multi-turn conversation memory.
- Conversation isolation using Thread ID.
- Automatic JSON Schema generation.

### LangChain

- ChatOpenAI integration.
- Tool definition using the @tool decorator.
- Tool binding.
- Agent creation with create_agent().
- Memory management with InMemorySaver.

### LangGraph

- StateGraph and MessagesState.
- Nodes and Edges.
- Conditional routing.
- ToolNode and tools_condition.
- Cyclic agent workflows.
- Checkpoint-based memory management.

## 5. Financial Tools

The agent currently supports three quantitative finance tools.

### Value at Risk (VaR)

Calculate one-day parametric VaR under the assumption
of normally distributed returns with zero mean.

### Expected Shortfall (ES)

Estimate the expected loss beyond the VaR threshold.

### Black-Scholes Option Pricing

Calculate European call and put option prices
under the Black-Scholes framework without dividends.

## 6. Agent Architecture

```mermaid
graph TD
    A[User Input] --> B[Azure OpenAI LLM]
    B --> C{Tool Call Required?}
    C -->|Yes| D[Financial Tools]
    D --> B
    C -->|No| E[Final Answer]
    F[Conversation Memory] <--> B
```

## 7. Project Structure

```text
financial-risk-agent/
├── main.py
├── agent.py
├── memory.py
├── tools.py
├── multi_agent.py
├── langchain_demo.py
├── lc_tools.py
├── lc_bind_tools.py
├── lc_agent.py
├── lc_memory_agent.py
├── langgraph_demo.py
├── langgraph_conditional.py
├── lg_agent.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 8. Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/azure-financial-ai-agent.git
cd azure-financial-ai-agent
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```bash
cp .env.example .env
```

Fill in the Azure OpenAI credentials in the .env file.

## 9. Environment Variables

```env
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_DEPLOYMENT=your_deployment_name
```

Never commit real API keys or credentials to GitHub.

## 10. Usage

Run the native OpenAI agent:

```bash
python multi_agent.py
```

Run the LangChain agent with memory:

```bash
python lc_memory_agent.py
```

Run the custom LangGraph agent:

```bash
python lg_agent.py
```

## 11. Example Results

Portfolio assumptions:

- Portfolio value: EUR 1,000,000
- Daily volatility: 2%

| Confidence Level | VaR | Expected Shortfall |
| --- | ---: | ---: |
| 95% | EUR 32,897.07 | EUR 41,254.26 |
| 99% | EUR 46,526.96 | EUR 53,304.28 |

Black-Scholes European call option:

- Spot price: 100
- Strike price: 100
- Time to maturity: 1 year
- Risk-free rate: 5%
- Volatility: 20%

Calculated option price: 10.4506

## 12. Future Improvements

- Financial regulatory document retrieval.
- Azure AI Search integration.
- RAG-based financial question answering.
- Multi-agent orchestration.
- MCP server and client integration.
- REST API development.
- Docker containerization.
- Azure cloud deployment.
- Automated testing and agent evaluation.

## 13. Disclaimer

This project is developed for educational and research purposes.
It is not intended for production financial decision-making.

## 14. Author

Jiajun Wang

- MSc in Quantitative Finance - Universite Paris-Saclay
- MSc in Mathematical Engineering - Sorbonne Universite

Interests: Quantitative Finance, Risk Management,
Generative AI, AI Engineering and Cloud Computing.
