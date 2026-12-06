# Azure Financial AI Agent

An end-to-end financial AI engineering project combining quantitative finance, financial risk management, large language models, retrieval-augmented generation (RAG), Model Context Protocol (MCP), and multi-agent orchestration on Microsoft Azure.

The project progressively evolves from native OpenAI API calls to a cloud-connected financial AI system with specialist agents, independent tool services, regulatory document retrieval, and human-controlled report generation. The backend is now containerized and deployed to Azure Container Apps, with an authenticated public HTTPS API and an internal MCP service. The final prototype adds an authenticated Chainlit interface, streaming, deterministic calculation commands, professional PDF reports, and SQLite-backed approval records. The v4 application has been deployed to Azure Container Apps; local Docker persistence has been tested.

## 1. Project Objectives

- Build AI agents from scratch using the OpenAI Python SDK.
- Integrate language and embedding models deployed on Microsoft Azure.
- Implement function calling, automated tool execution, and conversation memory.
- Develop custom agent workflows using LangChain and LangGraph.
- Implement local and cloud-based RAG pipelines.
- Build a financial regulatory knowledge base using Azure AI Search.
- Store original regulatory documents using Azure Blob Storage.
- Expose quantitative financial tools and regulatory retrieval through MCP.
- Implement supervisor-based multi-agent orchestration and dynamic routing.
- Introduce human approval before report-saving operations.
- Develop REST APIs, containerize the application, and deploy it to Azure.
- Build an interactive financial AI chat interface and evaluate system performance.

## 2. Technology Stack

| Category | Technologies |
| --- | --- |
| Programming | Python, asyncio, NumPy |
| AI frameworks | OpenAI Python SDK, LangChain, LangGraph |
| Models | GPT-4.1-mini, text-embedding-3-small |
| Cloud services | Microsoft Foundry, Azure OpenAI, Azure AI Search, Azure Blob Storage, Azure Container Registry, Azure Container Apps |
| Document processing | PyPDF, LangChain text splitters |
| Information retrieval | Embeddings, Cosine Similarity, HNSW, BM25, RRF, Hybrid Search, OData filters |
| Tool integration | MCP Python SDK 2.3.0, MCP Inspector, MCPAdapter |
| Communication | STDIO, Streamable HTTP, JSON-RPC for legacy MCP sessions |
| Structured data | JSON Schema, Pydantic, TypedDict |
| Workflow orchestration | Supervisor routing, specialist agents, checkpoints, human-in-the-loop |
| API development | FastAPI, Uvicorn, Pydantic, REST, HTTP, JSON |
| Containerization | Docker, Docker Compose, Buildx, Linux AMD64 |
| Cloud deployment | Azure CLI, Bash, YAML, revisions, internal and external ingress, scale to zero |
| Security | Managed Identity, RBAC (AcrPull), Azure Container Apps Secrets, HTTPS, Bearer token middleware |

### Additional application and evaluation technologies

- Chainlit, HTTPX and NDJSON streaming
- ReportLab and SQLite (report records and approval status)
- Pytest, retrieval metrics, LLM-as-a-judge and callback-based token accounting
- Future work: durable cloud storage, full checkpoint persistence, observability and CI/CD

## 3. Learning Roadmap

| Day | Topic | Status |
| --- | --- | --- |
| 1 | Azure OpenAI and Function Calling | Completed |
| 2 | AI Agents, Memory, LangChain and LangGraph | Completed |
| 3 | RAG, Azure AI Search and Azure Blob Storage | Completed |
| 4 | MCP, Multi-Agent Systems and Human-in-the-loop | Completed |
| 5 | FastAPI, Docker and Azure Deployment | Completed |
| 6 | Financial AI Agent Integration and Chainlit UI | Implemented |
| 7 | Evaluation, Testing and Documentation | Implemented; benchmarks require measured results |

Completion refers to the learning modules and prototype implementation, not production readiness.

## 4. Implemented Features

### 4.1 Azure OpenAI Integration

- Model deployment on Microsoft Foundry.
- OpenAI Python SDK integration and environment-based configuration.
- Prompt engineering, native function calling and token usage monitoring.
- Text embedding generation and batch embedding requests.

### 4.2 AI Agent Development

- Automatic tool selection and argument extraction.
- Iterative tool execution loops and parallel tool requests.
- Multi-turn conversation memory and thread-based conversation isolation.
- Automatic tool schema generation.
- Financial calculation and regulatory retrieval integration.

### 4.3 LangChain

- ChatOpenAI integration, `@tool`, `bind_tools()` and `create_agent()`.
- Conversation memory through `InMemorySaver`.
- PDF loading, standardized Document objects and recursive text splitting.
- OpenAIEmbeddings, InMemoryVectorStore and retriever interfaces.
- Asynchronous model and agent invocation.

### 4.4 LangGraph

- StateGraph, MessagesState and custom TypedDict state schemas.
- Nodes, edges, conditional routing and cyclic tool execution.
- ToolNode, tools_condition and message aggregation.
- Checkpoint-based memory management and recursion limits.
- Shared state and workflow composition.

### 4.5 Retrieval-Augmented Generation (RAG)

- Keyword retrieval and cosine similarity implemented from scratch.
- Exact vector search and Top-K retrieval.
- PDF text extraction, cleaning and metadata extraction.
- Fixed-size and recursive chunking with overlap.
- Native Python and LangChain-based local RAG pipelines.
- Context augmentation and grounded answer generation.
- Source filenames and PDF page citations.

### 4.6 Azure AI Search

- Search service connection, index creation and schema configuration.
- 1,536-dimensional vector fields and HNSW configuration.
- Batch document ingestion and URL-safe Base64 document identifiers.
- Persistent cloud-based vector storage.
- BM25 keyword search, HNSW vector search and RRF hybrid search.
- Metadata filtering using OData expressions.
- Comparison of retrieval methods and separation of indexing from query execution.

### 4.7 Azure Blob Storage

- Storage account configuration and private container management.
- PDF upload, listing and download using BlobServiceClient.
- Binary file handling and SHA-256 integrity verification.
- Persistent storage of original regulatory documents.

### 4.8 Financial RAG Agent

- General financial question answering.
- Quantitative risk calculations and European option pricing.
- Basel and FRTB document retrieval with source citations.
- Regulatory parameter extraction and combined retrieval/calculation tasks.
- Portfolio information retained across conversation turns in the single-agent workflow.

### 4.9 Model Context Protocol (MCP)

- MCP server and client development using Python SDK 2.3.0.
- Automatic tool registration, JSON Schema generation and dynamic tool discovery.
- Interactive testing with MCP Inspector.
- STDIO and Streamable HTTP transport.
- Independent local HTTP tool services.
- Asynchronous client programming, connection lifecycle and error handling.
- LangChain MCPAdapter integration and conversion to LangChain-compatible tools.
- Remote invocation of existing financial calculation and Azure RAG functions.

### 4.10 Multi-Agent Systems

- Supervisor-based orchestration with three specialist agents.
- Dedicated system prompts and application-level tool isolation.
- Agent and tool registries.
- Pydantic structured output for routing decisions.
- LLM-based dynamic task delegation.
- Shared state and cross-agent result transfer.
- Sequential specialist execution and final answer synthesis.
- Maximum specialist execution limits and execution tracing.

### 4.11 Human-in-the-loop (HITL)

- LangGraph `interrupt()` and `Command(resume=...)`.
- Workflow suspension and resumption using checkpoints.
- Explicit human approval and rejection branches.
- Composition of the supervisor workflow with a reporting workflow.
- UUID-based report identification and local Markdown report storage after approval.
- Separation of read-only analysis and report-saving side effects.

### 4.12 REST API Development

- FastAPI endpoints for health checks, financial calculations and supervisor-based chat.
- Pydantic request validation and structured response models.
- Asynchronous multi-agent execution with request identifiers, specialist traces and execution timing.
- Request timeout handling and HTTP error responses.
- Local and cloud Python API clients using the standard-library HTTP client.

### 4.13 Docker and Azure Deployment

- Reusable Python 3.14 Linux container image for both FastAPI and the independent MCP service.
- Docker Compose service discovery and dependency startup checks for local development.
- Cross-platform AMD64 image builds from an ARM64 Mac using Docker Buildx.
- Private Azure Container Registry with versioned images (`v1` and `v2`).
- Azure Container Apps deployment in France Central, with a shared environment and internal HTTPS communication.
- User-assigned Managed Identity and the AcrPull role for private registry access; registry administrator access disabled.
- Application-level secrets referenced by environment variables; no real `.env` file included in the Docker image.
- Bearer token authentication middleware protecting business endpoints, with a public health endpoint.
- YAML-based revision deployment with explicit command and argument arrays.
- External HTTPS ingress for the API only; MCP remains internal.
- HTTP-based scaling configuration of zero to one replica per application.

### 4.14 Full-stack application (Day 6)

- Chainlit frontend with password authentication and server-side API credentials.
- Bounded session conversation history, reset, NDJSON streaming and specialist execution visualization.
- Report drafting, human approval and Markdown/PDF export.
- Separate Python 3.13 frontend and Python 3.14 backend environments with pinned dependency constraints.
- Three-service Docker Compose architecture and Azure Container Apps deployment.

### 4.15 Evaluation and optimization (Day 7)

- Golden datasets and deterministic numeric evaluation with absolute tolerances.
- Pytest unit and API integration tests; report and database regression tests.
- Page-level Precision@K, Recall@K, MRR and NDCG for keyword, vector and hybrid search.
- Structured LLM judge for faithfulness, relevance, correctness and unsupported claims.
- Experimental fast routing and latency/cost benchmarks; callback-based model usage accounting.
- Explicit `/calc` and `/report` commands for validated, deterministic calculations and structured reporting.
- SQLite report repository with atomic approval transitions, authenticated downloads and local Docker volume persistence.

## 5. Financial and Regulatory Tools

The integrated financial MCP server exposes four core tools:

| Tool | Purpose |
| --- | --- |
| `calculate_var` | One-day parametric Value at Risk |
| `calculate_es` | One-day parametric Expected Shortfall |
| `calculate_option_price` | Black-Scholes European option pricing |
| `search_regulation` | Hybrid retrieval from the historical Basel knowledge base |

### 5.1 Value at Risk (VaR)

Calculate one-day parametric VaR assuming normally distributed returns with zero mean.

$$
VaR_{\alpha}=V\sigma\Phi^{-1}(\alpha)
$$

Where $V$ is portfolio value, $\sigma$ is daily portfolio volatility, $\alpha$ is the confidence level, and $\Phi$ is the standard normal cumulative distribution function.

### 5.2 Expected Shortfall (ES)

Calculate the average loss in the tail beyond the VaR threshold under a continuous normal loss distribution.

$$
ES_{\alpha}=V\sigma\frac{\phi(\Phi^{-1}(\alpha))}{1-\alpha}
$$

Here $\phi$ is the standard normal probability density function. ES is a tail mean, not a minimum or maximum loss.

### 5.3 Black-Scholes Option Pricing

Calculate European call and put option prices without dividends.

$$
C=S_0\Phi(d_1)-Ke^{-rT}\Phi(d_2)
$$

$$
P=Ke^{-rT}\Phi(-d_2)-S_0\Phi(-d_1)
$$

$$
d_1=\frac{\ln(S_0/K)+(r+\sigma^2/2)T}{\sigma\sqrt{T}},\qquad d_2=d_1-\sigma\sqrt{T}
$$

### 5.4 Regulatory Search

Retrieve financial regulatory excerpts through Azure AI Search hybrid retrieval. Topics include Basel III, FRTB, the Internal Models Approach (IMA), Expected Shortfall, liquidity horizons, backtesting, market risk capital requirements and Profit and Loss Attribution (PLA).

The tool returns document excerpts with source filenames, PDF page numbers and chunk metadata. Answer generation is handled by the agent rather than by a separate LLM inside the retrieval tool.

## 6. System Architecture

### 6.1 Single-Agent Architecture

```mermaid
graph TD
    A[User Input] --> B[LangGraph Agent]
    B --> C[Azure OpenAI GPT-4.1-mini]
    C --> D{Tool Call Required?}
    D -->|Yes| E[Financial or Regulatory Tools]
    E --> C
    D -->|No| F[Final Answer]
    G[Conversation Memory] <--> B
```

### 6.2 Document Indexing Pipeline

```mermaid
graph TD
    A[Original Basel PDF] --> B[PDF Loading and Cleaning]
    B --> C[Chunking and Metadata]
    C --> D[Azure OpenAI Embeddings]
    D --> E[Azure AI Search Index]
    E --> F[Text, Metadata and HNSW Vectors]
    A --> G[Private Azure Blob Storage]
```

The current indexing pipeline reads local PDFs. Blob Storage preserves original files independently; automated ingestion from Blob Storage is planned.

### 6.3 Hybrid Search Pipeline

```mermaid
graph TD
    A[User Query] --> B[BM25 Keyword Search]
    A --> C[Query Embedding]
    C --> D[HNSW Vector Search]
    B --> E[Reciprocal Rank Fusion]
    D --> E
    E --> F[Top-K Documents and Metadata]
    F --> G[Context Augmentation]
    G --> H[LLM Answer with Source Citations]
```

### 6.4 MCP and Multi-Agent Architecture

```mermaid
graph TD
    U[User Request] --> S[Supervisor Agent]
    S --> R{Structured Routing Decision}
    R -->|risk| A[Risk Agent]
    R -->|pricing| B[Pricing Agent]
    R -->|regulatory| C[Regulatory Agent]
    R -->|finish| F[Final Answer]
    A --> M[MCPAdapter]
    B --> M
    C --> M
    M <-->|Streamable HTTP| T[Financial MCP Server]
    T --> V[VaR and ES Tools]
    T --> P[Black-Scholes Tool]
    T --> K[Regulatory Search Tool]
    K --> E[Azure OpenAI Embeddings]
    K --> Q[Azure AI Search]
    A --> X[Shared Specialist Results]
    B --> X
    C --> X
    X --> S
```

All agents can share the same Azure model deployment while using separate prompts and tool sets.

| Agent | Responsibility | Available tools |
| --- | --- | --- |
| Supervisor | Analyze tasks, delegate work and synthesize results | Specialist routing |
| Risk Agent | Quantitative market risk | calculate_var, calculate_es |
| Pricing Agent | European derivatives pricing | calculate_option_price |
| Regulatory Agent | Historical Basel regulatory research | search_regulation |

The supervisor delegates one specialist task at a time and reviews completed results before selecting the next action. Tool isolation is implemented at the application layer, not as server-side authorization.

### 6.5 Human-in-the-loop Reporting Workflow

```mermaid
graph TD
    A[Report Request] --> B[Multi-Agent Supervisor Workflow]
    B --> C[Generated Report]
    C --> D[Interrupt and Checkpoint]
    D --> E{Human Approval}
    E -->|Approve| F[Save Local Markdown Report]
    E -->|Reject| G[Cancel Report Saving]
    F --> H[End]
    G --> H
```

The reporting workflow wraps the supervisor workflow. Approval controls the local report-saving operation, not the preceding model or retrieval requests.

### 6.6 Cloud Deployment Architecture (Day 5 legacy API)

```mermaid
graph TD
    U[Local Python API Client] -->|HTTPS and Bearer Token| A
    subgraph ACA[Azure Container Apps Environment]
        A[Secure FastAPI - port 8001] --> S[Supervisor and Specialist Agents]
        S -->|Internal HTTPS MCP| M[Financial MCP Server - port 8000]
        M --> T[Financial Calculation Tools]
        M --> R[Regulatory Retrieval]
    end
    S --> L[Azure OpenAI GPT-4.1-mini]
    R --> E[Azure OpenAI Embeddings]
    R --> Q[Azure AI Search]
    G[Private Azure Container Registry] -.->|Managed Identity and AcrPull| A
    G -.->|Managed Identity and AcrPull| M
```

Both services reuse the same application image with different startup commands. The API uses the authenticated `v2` image; the MCP service retains `v1` with internal ingress. The two services use separate runtime environment configurations. The API does not require the Azure Search API key; retrieval is delegated to the MCP service.

## 7. Project Structure

```text
azure-financial-ai-agent/
├── 01_azure_llm/
│   ├── main.py
│   └── agent.py
├── 02_agent_development/
│   ├── memory.py
│   ├── tools.py
│   ├── multi_agent.py
│   ├── langchain_demo.py
│   ├── lc_tools.py
│   ├── lc_bind_tools.py
│   ├── lc_agent.py
│   ├── lc_memory_agent.py
│   ├── langgraph_demo.py
│   ├── langgraph_conditional.py
│   └── lg_agent.py
├── 03_rag/
│   ├── data/                       # Local PDF files (not committed)
│   ├── rag_demo.py
│   ├── embedding_demo.py
│   ├── similarity_demo.py
│   ├── vector_search.py
│   ├── document_loader.py
│   ├── local_rag.py
│   ├── langchain_rag.py
│   ├── azure_search_demo.py
│   ├── create_search_index.py
│   ├── upload_search_documents.py
│   ├── search_comparison.py
│   ├── azure_rag.py
│   ├── blob_storage.py
│   ├── rag_tools.py
│   └── rag_agent.py
├── 04_mcp_multi_agent/
│   ├── mcp_server_demo.py
│   ├── mcp_client_demo.py
│   ├── mcp_http_server.py
│   ├── mcp_http_client.py
│   ├── mcp_agent.py
│   ├── financial_mcp_server.py
│   ├── specialist_agents.py
│   ├── supervisor_agent.py
│   ├── hitl_demo.py
│   └── supervisor_hitl.py
├── 05_api_deployment/
│   ├── api_demo.py
│   ├── financial_api.py
│   ├── agent_api.py
│   ├── api_client.py
│   ├── mcp_server.py
│   ├── deploy_mcp.sh
│   ├── deploy_api.sh
│   ├── secure_api.py
│   ├── secure_api_deployment.yaml
│   └── cloud_api_client.py
├── 06_application/
│   ├── chainlit_demo.py
│   ├── azure_api_client.py
│   ├── app.py
│   ├── conversation_memory.py
│   ├── memory_app.py
│   ├── streaming_demo.py
│   ├── streaming_app_demo.py
│   ├── streaming_agent.py
│   ├── streaming_api.py
│   ├── streaming_client.py
│   ├── streaming_app.py
│   ├── step_demo.py
│   ├── workflow_visualizer.py
│   ├── visualization_app.py
│   ├── approval_demo.py
│   ├── report_workflow.py
│   ├── report_api.py
│   ├── report_client.py
│   ├── hitl_app.py
│   ├── report_exporter.py
│   ├── download_api.py
│   ├── download_client.py
│   ├── download_app.py
│   ├── authenticated_app.py
│   ├── deploy_backend.sh
│   ├── deploy_frontend.sh
│   ├── final_client.py
│   ├── final_app.py
│   ├── requirements.txt
│   └── constraints.txt
├── 07_evaluation/
│   ├── datasets/
│   │   ├── golden_dataset.json
│   │   ├── baseline_results.json
│   │   ├── rag_dataset.json
│   │   └── hallucination_dataset.json
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_financial_tools.py
│   │   ├── test_financial_api.py
│   │   ├── test_guardrails.py
│   │   ├── test_professional_report.py
│   │   └── test_report_repository.py
│   ├── evaluate_baseline.py
│   ├── rag_metrics.py
│   ├── evaluate_rag.py
│   ├── llm_judge.py
│   ├── evaluate_hallucination.py
│   ├── evaluate_rag_answers.py
│   ├── fast_router.py
│   ├── optimized_agent.py
│   ├── benchmark_latency.py
│   ├── token_tracker.py
│   ├── token_demo.py
│   ├── benchmark_cost.py
│   ├── financial_guardrails.py
│   ├── guarded_agent.py
│   ├── professional_report.py
│   ├── report_demo.py
│   ├── report_repository.py
│   ├── final_api.py
│   └── results/                    # Generated, not committed
├── data/                           # Local SQLite database, not committed
├── reports/                        # Generated locally (not committed)
├── Dockerfile
├── compose.yaml
├── Dockerfile.backend
├── Dockerfile.frontend
├── Dockerfile.frontend.azure
├── compose.full.yaml
├── Dockerfile.backend.v4
├── Dockerfile.frontend.v4
├── compose.v4.yaml
├── requirements-dev.txt
├── pytest.ini
├── .dockerignore
├── constraints.txt
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The repository is organized into standalone learning modules. The original PDF, generated reports and real credentials should remain outside version control.

## 8. Installation

### 8.1 Clone and Configure Python

```bash
git clone https://github.com/charles00743/azure-financial-ai-agent.git
cd azure-financial-ai-agent
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -c constraints.txt
pip check
cp .env.example .env
```

Development and testing were performed on macOS using Python 3.14 and MCP SDK 2.3.0. Other Python versions and dependency combinations have not been systematically tested.

The constraints file records the development environment dependency versions; platform compatibility should be checked when reproducing the build. Docker Desktop (or a compatible Docker Engine with Compose and Buildx) and Azure CLI are required for Day 5 deployment. Node.js and npm/npx are additionally required if using MCP Inspector. They are not required for the Python-only MCP client demonstrations.

### 8.2 Download the Regulatory PDF

```bash
mkdir -p 03_rag/data
```

Download the Bank for International Settlements publication *Minimum capital requirements for market risk*, January 2019 (revised February 2019):

- Official PDF: https://www.bis.org/bcbs/publ/d457.pdf
- Local path: `03_rag/data/basel_market_risk.pdf`

This historical publication is used for educational purposes and is not included in the repository.

### 8.3 Configure Azure Resources

- Azure OpenAI resource with GPT-4.1-mini and text-embedding-3-small deployments.
- Azure AI Search service and an index configured for 1,536-dimensional vectors.
- Azure Storage Account and private Blob container for the storage demonstration.
- Private Azure Container Registry (Basic SKU in the demonstrated environment).
- Azure Container Apps environment with internal MCP and v4 API services and an authenticated external Chainlit frontend. The legacy API may be retained separately.
- User-assigned Managed Identity with AcrPull scoped to the registry (for the registry RBAC permission mode used in this project).

Azure services may incur infrastructure and usage costs. Blob Storage is not required for querying an already populated search index.

## 9. Environment Variables

Configure the following values in the local `.env` file:

```dotenv
# Azure OpenAI
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.services.ai.azure.com/openai/v1/
AZURE_OPENAI_DEPLOYMENT=gpt-4.1-mini
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small
AZURE_AI_PROJECT_ENDPOINT=your_project_endpoint

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search-service.search.windows.net
AZURE_SEARCH_API_KEY=your_search_api_key
AZURE_SEARCH_INDEX_NAME=basel-risk-index

# Azure Blob Storage
AZURE_STORAGE_CONNECTION_STRING=your_connection_string
AZURE_STORAGE_CONTAINER=regulatory-documents

# MCP and authenticated cloud API
MCP_SERVER_URL=http://127.0.0.1:8000/mcp
FINANCIAL_API_URL=https://your-container-app.azurecontainerapps.io
FINANCIAL_API_TOKEN=your_generated_api_token
FINANCIAL_STREAM_API_URL=http://127.0.0.1:8004

# Chainlit authentication
CHAINLIT_USERNAME=admin
CHAINLIT_PASSWORD=your_generated_password
CHAINLIT_AUTH_SECRET=your_generated_signing_secret

# Optional report database path
# REPORT_DB_PATH=data/reports.sqlite3
```

The project endpoint is included for configuration reference and is not required by the current direct OpenAI SDK calls. The earlier MCP examples use `http://127.0.0.1:8000/mcp`. The deployment API reads `MCP_SERVER_URL` from its environment; Docker Compose and Azure override it for their respective networks. Generate the shared API token locally with `python -c "import secrets; print(secrets.token_urlsafe(32))"` and keep it private.

Never commit real API keys, storage connection strings, sensitive reports or other credentials to GitHub.

## 10. Usage

Sections 10.1–10.16 preserve earlier learning examples; use 10.17–10.21 for the final application.

Run commands from the project root with the virtual environment activated.

### 10.1 Azure OpenAI Fundamentals

```bash
python 01_azure_llm/main.py
python 01_azure_llm/agent.py
```

### 10.2 Agent Development

```bash
python 02_agent_development/multi_agent.py
python 02_agent_development/lc_memory_agent.py
python 02_agent_development/lg_agent.py
```

The historical filename `multi_agent.py` refers to a native single-agent implementation with multiple tools. The supervisor-based multi-agent implementation is in Day 4.

### 10.3 RAG Fundamentals and Local RAG

```bash
python 03_rag/rag_demo.py
python 03_rag/embedding_demo.py
python 03_rag/similarity_demo.py
python 03_rag/vector_search.py
python 03_rag/document_loader.py
python 03_rag/local_rag.py
python 03_rag/langchain_rag.py
```

### 10.4 Azure AI Search

Initialize the search index and ingest documents:

```bash
python 03_rag/azure_search_demo.py
python 03_rag/create_search_index.py
python 03_rag/upload_search_documents.py
```

After initial indexing, query the persistent cloud index:

```bash
python 03_rag/search_comparison.py
python 03_rag/azure_rag.py
```

Existing documents do not need to be re-embedded for each query.

### 10.5 Azure Blob Storage

```bash
python 03_rag/blob_storage.py
shasum -a 256 03_rag/data/basel_market_risk.pdf
shasum -a 256 03_rag/data/downloaded_basel_market_risk.pdf
```

After verification, remove the downloaded duplicate to avoid duplicate ingestion:

```bash
rm 03_rag/data/downloaded_basel_market_risk.pdf
```

### 10.6 Integrated Financial RAG Agent

```bash
python 03_rag/rag_tools.py
python 03_rag/rag_agent.py
```

The interactive single-agent application supports `reset` and `exit` commands.

### 10.7 MCP Server, Client and Inspector

Run the STDIO client demonstration. The client starts its own server subprocess:

```bash
python 04_mcp_multi_agent/mcp_client_demo.py
```

Launch MCP Inspector:

```bash
npx -y @modelcontextprotocol/inspector .venv/bin/python 04_mcp_multi_agent/mcp_server_demo.py
```

### 10.8 Streamable HTTP MCP

Terminal 1:

```bash
python 04_mcp_multi_agent/mcp_http_server.py
```

Terminal 2:

```bash
python 04_mcp_multi_agent/mcp_http_client.py
```

The local endpoint is `http://127.0.0.1:8000/mcp`.

### 10.9 Financial MCP Agent

Stop the demonstration HTTP server before starting the financial server on the same port.

Terminal 1:

```bash
python 04_mcp_multi_agent/financial_mcp_server.py
```

Keep the server running. In terminal 2:

```bash
python 04_mcp_multi_agent/mcp_agent.py
```

### 10.10 Supervisor Multi-Agent System

With the financial MCP server running, test the individual specialists or automatic supervisor routing:

```bash
python 04_mcp_multi_agent/specialist_agents.py
python 04_mcp_multi_agent/supervisor_agent.py
```

Example requests:

```text
Calculate the 99% one-day VaR and Expected Shortfall for a portfolio
worth 1 million euros with daily volatility of 2%.

Price a European call with S=100, K=100, T=1, r=5% and volatility=20%.

What confidence level is used for Expected Shortfall under the Basel
internal models approach?

Retrieve the Basel ES confidence level, then calculate the one-day
parametric Expected Shortfall for a portfolio worth 1 million euros
with daily volatility of 2%.
```

The supervisor currently initializes a new task state for each request; cross-turn memory is not yet implemented in this workflow.

### 10.11 Human-in-the-loop Reporting

Test the standalone approval demonstration (no Azure or MCP connection needed):

```bash
python 04_mcp_multi_agent/hitl_demo.py
```

With the financial MCP server running, execute the integrated reporting workflow:

```bash
python 04_mcp_multi_agent/supervisor_hitl.py
```

Example request:

```text
Generate a financial risk report for a portfolio worth 1 million euros
with daily volatility of 2%. Calculate the 99% one-day VaR and
Expected Shortfall.
```

Review the generated report and enter `yes` or `no` at the approval prompt. Approved reports are designed to be saved to `reports/risk_report_<uuid>.md`; rejected reports are not saved.

### 10.12 Local REST API

Run the introductory API or the calculation-only API (one at a time):

```bash
python -m uvicorn api_demo:app --app-dir 05_api_deployment --host 127.0.0.1 --port 8001
# Alternatively:
python -m uvicorn financial_api:app --app-dir 05_api_deployment --host 127.0.0.1 --port 8001
```

For the integrated API, start the financial MCP service in one terminal:

```bash
python 05_api_deployment/mcp_server.py
```

In another terminal, with the virtual environment activated:

```bash
python -m uvicorn agent_api:app --app-dir 05_api_deployment --host 127.0.0.1 --port 8001
```

Use `python 05_api_deployment/api_client.py` in a third terminal or visit `http://127.0.0.1:8001/docs`. The original API is for local or internal use only; it has no authentication middleware.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Basic application liveness |
| POST | `/calculate/var` | Parametric VaR |
| POST | `/calculate/es` | Parametric ES |
| POST | `/calculate/option` | European option pricing |
| POST | `/chat` | Supervisor-based financial agent |

Example calculation request:

```bash
curl http://127.0.0.1:8001/calculate/var \
  -H 'Content-Type: application/json' \
  -d '{"portfolio_value":1000000,"volatility":0.02,"confidence":0.99}'
```

### 10.13 Local Docker Compose

From the project root, with Docker running and `.env` configured:

```bash
docker build -t financial-ai-agent:local .
docker compose up -d
docker compose ps
curl http://127.0.0.1:8001/health
```

Compose overrides the MCP server host to `0.0.0.0` and configures the API with `http://mcp-server:8000/mcp`. Only the API port is published on the local loopback interface. The original Compose configuration runs the unauthenticated learning API and should not be exposed publicly.

Stop local services when finished:

```bash
docker compose down
```

### 10.14 Azure Image Build and Registry

The demonstrated Azure deployment uses Linux AMD64 images. Build from the project root:

```bash
docker buildx build --platform linux/amd64 --load -t financial-ai-agent:azure-v2 .
docker image inspect financial-ai-agent:azure-v2 --format '{{.Os}}/{{.Architecture}}'
docker run --rm --platform linux/amd64 financial-ai-agent:azure-v2 pip check
docker run --rm --platform linux/amd64 financial-ai-agent:azure-v2 \
  sh -c 'test -f /app/05_api_deployment/secure_api.py && test ! -f /app/.env && echo PASS'
```

Authenticate to your own registry and upload the image (replace the example registry name):

```bash
az login
ACR_NAME=your-registry-name
az acr login --name "$ACR_NAME"
ACR_LOGIN_SERVER=$(az acr show --name "$ACR_NAME" --query loginServer -o tsv)
docker tag financial-ai-agent:azure-v2 "$ACR_LOGIN_SERVER/financial-ai-agent:v2"
docker push "$ACR_LOGIN_SERVER/financial-ai-agent:v2"
```

The original deployment used a separately built `v1` image for the MCP server and initial internal API. The `v2` image includes the secure API entry point.

### 10.15 Azure Container Apps Deployment

The deployment scripts are learning examples and require resource names, model deployment names, endpoints and secrets appropriate to the target subscription. Replace environment-specific values before reuse. Do not use the initial `deploy_api.sh` to expose an unauthenticated API publicly.

Deployment sequence:

1. Register the required Azure resource providers (`Microsoft.App` and `Microsoft.OperationalInsights`) and create the Container Apps environment.
2. Create a user-assigned Managed Identity and grant AcrPull on the private registry. Ensure the registry supports the authentication mode required by Container Apps.
3. Deploy the internal MCP server with `deploy_mcp.sh`, after configuring the script and local `.env` for your resources.
4. Deploy the initial API internally with `deploy_api.sh` to establish its registry authentication, secrets and environment configuration.
5. Create the `financial-api-token` application secret and configure the `FINANCIAL_API_TOKEN` environment variable via `secretRef`.
6. Adapt `secure_api_deployment.yaml` to the target environment and update the API using the structured YAML configuration.
7. Verify the secure revision starts, accepts valid tokens and rejects missing or invalid tokens. Deactivate all older unauthenticated revisions before enabling external HTTPS ingress.
8. Confirm public health and unauthorized-request responses, then test an authenticated business request.
9. Configure both applications to scale between zero and one replica and verify that older revisions are inactive.

Example update (after preparing the application and its secrets):

```bash
az containerapp update \
  --name financial-agent-api \
  --resource-group your-resource-group \
  --yaml 05_api_deployment/secure_api_deployment.yaml
```

The YAML explicitly represents Uvicorn arguments as an array. This resolved a deployment issue where CLI option parsing and Portal text fields passed arguments incorrectly. Inspect the resulting revision and startup logs before assigning traffic or enabling public access.

The prototype uses application secrets rather than Key Vault. Shell scripts should only source trusted local configuration; avoid tracing commands that handle secrets. The deployment scripts use the original internal API for initial setup, and the final secure revision is configured separately through YAML.

### 10.16 Authenticated Cloud API Client

Set `FINANCIAL_API_URL` to your own public HTTPS API base URL and `FINANCIAL_API_TOKEN` to the matching secret in `.env`.

```bash
python 05_api_deployment/cloud_api_client.py
```

Example prompt:

```text
Calculate 99% VaR for a EUR 1 million portfolio with 2% daily volatility.
```

The client sends a Bearer-authenticated JSON request to `/chat` and displays the answer, request ID, specialist execution count, specialist tasks, server execution time and total client response time. Enter `exit` to quit. Local Docker services are not required when using the cloud client.

For a public endpoint, test without a token:

```bash
curl -i "$API_URL/health"
curl -i "$API_URL/chat" -H 'Content-Type: application/json' \
  -d '{"question":"What is VaR?"}'
```

Set `API_URL` in the shell to your own HTTPS endpoint first. Expected responses are HTTP 200 for health and HTTP 401 for unauthenticated chat. If authentication fails open, immediately restore internal ingress.

### 10.17 Final v4 application: Docker quick start

Prerequisites: populated Azure AI Search index, working Azure model deployments, Docker with Compose, and a configured `.env`. Use separate strong randomly generated values for `FINANCIAL_API_TOKEN`, `CHAINLIT_PASSWORD` and `CHAINLIT_AUTH_SECRET`.

```bash
docker compose -f compose.v4.yaml config --quiet
docker compose -f compose.v4.yaml build
docker compose -f compose.v4.yaml up -d
docker compose -f compose.v4.yaml ps -a
```

Open http://127.0.0.1:8003 and authenticate using your configured credentials. Only the frontend port is published to the local host. The API and MCP services communicate over the Compose network.

```mermaid
flowchart TD
  U[Browser] --> F[Authenticated Chainlit]
  F --> A[FastAPI v4]
  A --> G[Structured extraction and Python calculations]
  A --> S[LangGraph Supervisor]
  S --> M[Financial MCP]
  M --> R[Azure AI Search]
  M --> E[Azure OpenAI embeddings]
  S --> L[Azure OpenAI chat]
  G --> L
  G --> D[(SQLite report repository)]
  D --> P[Approved PDF or Markdown]
```

| Chat command | Behavior |
| --- | --- |
| Ordinary question | Original streaming Supervisor, MCP and RAG |
| `/calc <question>` | Validated deterministic calculation |
| `/report <question>` | Structured portfolio report and approval prompt |
| `/pending` | List pending reports |
| `/review <report ID>` | Resume report review |
| `/download <report ID>` | Download approved report |
| `/reset` | Clear current chat history |

Example commands (enter in the web chat, not a shell):

```text
/calc Calculate 99% one-day Expected Shortfall for a EUR 1 million portfolio with 2% daily volatility.
/report Calculate 99% one-day VaR and ES for a EUR 1 million portfolio with 2% daily volatility.
```

The theoretical outputs are EUR 53,304.28 for ES and EUR 46,526.96 for VaR under the zero-mean Gaussian model. Approve a report, retain its UUID, and recreate the containers to verify local persistence:

```bash
docker compose -f compose.v4.yaml down
docker compose -f compose.v4.yaml up -d
```

Use `/download <report ID>` in the web chat. Do not use `down -v` unless you intend to delete the database volume. Legacy Day 6 report IDs are not migrated to the v4 repository.

### 10.18 Run v4 without Docker

Set up a separate frontend environment (Python 3.13):

```bash
python3.13 -m venv .venv-ui-clean
source .venv-ui-clean/bin/activate
python -m pip install -r 06_application/requirements.txt -c 06_application/constraints.txt
python -m pip check
deactivate
```

Run the following in three separate terminals, from the repository root.

Terminal 1 (backend environment):

```bash
source .venv/bin/activate
python 05_api_deployment/mcp_server.py
```

Terminal 2 (backend environment):

```bash
source .venv/bin/activate
export MCP_SERVER_URL=http://127.0.0.1:8000/mcp
python -m uvicorn final_api:app --app-dir 07_evaluation --host 127.0.0.1 --port 8004
```

Terminal 3 (frontend environment):

```bash
source .venv-ui-clean/bin/activate
export FINANCIAL_STREAM_API_URL=http://127.0.0.1:8004
chainlit run 06_application/final_app.py --host 127.0.0.1 --port 8003
```

Do not start a Compose stack using the same published frontend port simultaneously.

### 10.19 v4 API and approval workflow

The new endpoints require a Bearer token. The frontend stores the service token server-side.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/v4/calculate` | Extract parameters, validate and calculate |
| POST | `/v4/reports` | Create pending report |
| GET | `/v4/reports/pending` | List pending reports |
| GET | `/v4/reports/{report_id}` | Retrieve report and status |
| POST | `/v4/reports/{report_id}/decision` | Approve or reject with strict boolean |
| GET | `/v4/reports/{report_id}/download?format=pdf` | Download approved report; also supports `md` |

The repository uses parameterized SQL and a conditional update from pending to approved/rejected. Unauthorized requests return 401; unapproved downloads return 403; unknown report IDs return 404; duplicate decisions return 409. This is report-level persistence, not full LangGraph checkpoint persistence.

### 10.20 Evaluation and regression tests

```bash
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest
mkdir -p 07_evaluation/results
python -m pytest --junitxml=07_evaluation/results/pytest_results.xml
python 07_evaluation/evaluate_baseline.py
python 07_evaluation/rag_metrics.py
python 07_evaluation/evaluate_rag.py
python 07_evaluation/llm_judge.py
python 07_evaluation/evaluate_hallucination.py
python 07_evaluation/evaluate_rag_answers.py
python 07_evaluation/token_demo.py
python 07_evaluation/report_demo.py
```

The retrieval and judge scripts make live Azure calls. The following benchmarks additionally require the local MCP server running in another terminal:

```bash
export MCP_SERVER_URL=http://127.0.0.1:8000/mcp
python 07_evaluation/optimized_agent.py
python 07_evaluation/benchmark_latency.py
python 07_evaluation/benchmark_cost.py
```

Keep evaluation outputs private; they may contain prompts, retrieved documents or financial parameters. Benchmark results must be measured, not inferred from illustrative examples.

### 10.21 Final Azure deployment

Build Linux AMD64 images and push to your private registry:

```bash
docker buildx build --platform linux/amd64 --load -f Dockerfile.backend.v4 -t financial-ai-agent:azure-v4 .
docker buildx build --platform linux/amd64 --load -f Dockerfile.frontend.v4 -t financial-ai-ui:azure-v2 .
```

Use your own ACR name and existing Azure environment. Configure the backend with the internal MCP HTTPS endpoint and Azure OpenAI credentials, and the frontend with the internal API HTTPS endpoint, shared API token, password and signing secret. Inject credentials through Container Apps Secrets, not image layers. The backend image serves port 8004 and the frontend image port 8003. Only the authenticated frontend needs external HTTPS ingress. Check existing command/args overrides before updating images; inspect revision status and logs after each update. Validate calculations, report approval/download and RAG with local Docker stopped.

The demonstrated deployment updated the existing backend and frontend Container Apps to backend v4 and frontend v2 images. The MCP server was reused. The cloud SQLite storage is temporary; the local Docker volume is not transferred to Azure. Keep needed reports before changing replicas or revisions. Scale idle services down when appropriate, remembering that cold starts and state loss may result and other Azure charges can continue.

## 11. Experimental Results

### 11.1 Quantitative Financial Calculations

Assumptions: portfolio value EUR 1,000,000, daily volatility 2%, normally distributed returns with zero mean, one-day horizon.

| Confidence Level | Parametric VaR (EUR) | Parametric ES (EUR) |
| --- | ---: | ---: |
| 95% | 32,897.07 | 41,254.26 |
| 97.5% | 39,199.28 | 46,756.06 |
| 99% | 46,526.96 | 53,304.28 |

Black-Scholes European call with spot 100, strike 100, maturity 1 year, risk-free rate 5% and annual volatility 20%: **10.4506**.

### 11.2 Regulatory Knowledge Base

| Parameter | Value |
| --- | --- |
| Source | Basel Market Risk Standard (2019) |
| PDF size | 1,345,132 bytes |
| Document chunks | 514 |
| Fixed chunk size | 1,000 characters |
| Chunk overlap | 200 characters |
| Embedding model | text-embedding-3-small |
| Vector dimensions | 1,536 |
| Vector algorithm | HNSW |
| Keyword ranking | BM25 |
| Hybrid ranking | RRF |
| RAG final Top-K | 5 |
| RAG vector candidates | 20 |

### 11.3 Regulatory Question Answering

Example question: What confidence level is used for Expected Shortfall under the Basel internal models approach?

- Retrieved confidence level: 97.5%, one-tailed.
- Source: `basel_market_risk.pdf`, PDF page 95, paragraph MAR33.3.
- Both native Python and LangChain RAG demonstrations retrieved the relevant confidence level.

### 11.4 Retrieval Methods

| Method | Algorithm | Main purpose |
| --- | --- | --- |
| Keyword search | BM25 | Financial terminology and lexical matching |
| Vector search | HNSW | Semantic similarity |
| Hybrid search | RRF | Combined ranking |

Raw scores from different retrieval algorithms are not directly comparable. Systematic retrieval-quality benchmarking is planned.

### 11.5 Blob Storage Validation

PDF upload, listing and download were successfully tested. The original and downloaded files had identical SHA-256 hashes, verifying file integrity.

### 11.6 MCP Validation

| Test | Observed result |
| --- | --- |
| Dynamic tool discovery | Three demonstration tools discovered |
| Automatic JSON Schema generation | Passed |
| STDIO communication | Passed |
| Streamable HTTP communication | Successful requests and subsequent agent calls |
| Addition | 30.0 |
| Investment profit | 200.0 |
| Percentage return | 20.0 |
| Invalid initial investment | Tool error returned without crashing the client |
| Client connection cleanup | Passed |
| Financial MCP integration | Successful regulatory and ES calls in supervisor test |

The invalid-input test also showed that the SDK returned a generic tool error to the client while preserving the original exception in server logs.

### 11.7 Multi-Agent Sequential Execution

Test request: retrieve the historical Basel ES confidence level, then calculate one-day parametric ES for a portfolio worth EUR 1 million with daily volatility of 2%.

Observed execution:

```text
Supervisor -> Regulatory Agent
Regulatory Agent -> MCP search_regulation -> Azure AI Search
Regulatory Agent -> 97.5%, PDF page 95
Supervisor -> Risk Agent
Risk Agent -> MCP calculate_es(confidence=0.975)
Risk Agent -> approximately EUR 46,756
Supervisor -> Finish
Specialist executions: 2
```

This test demonstrates successful sequential task delegation, cross-agent information transfer, remote MCP tool invocation and final answer synthesis.

The result is an illustrative one-day parametric ES, not a complete FRTB regulatory capital calculation. The observed final answer also contained an imprecise tail-loss interpretation and omitted some limitations; these issues are candidates for the evaluation phase.

### 11.8 Human-in-the-loop

The standalone approval demonstration and integrated reporting workflow implement separate approval and rejection paths using LangGraph checkpointing and interruption. The integrated workflow writes an approved report to a local Markdown file. Detailed automated assertions and saved-report verification remain to be documented.

### 11.9 API, Container and Security Validation

| Test | Observed result |
| --- | --- |
| Local Docker Compose startup | API and MCP services ran together |
| AMD64 image build on ARM64 macOS | Completed |
| Private ACR image push | v1 and v2 available |
| Container Apps startup | Both services deployed; Uvicorn startup verified |
| Internal MCP communication | HTTP 200 in cloud request logs |
| Local missing / incorrect API token | HTTP 401 |
| Secure cloud revision with valid token | HTTP 200 on protected documentation endpoint |
| Public HTTPS health endpoint | HTTP 200 |
| Public chat request without token | HTTP 401 |
| Authenticated public chat request | Successful financial agent response |
| Scale to zero configuration | Both apps configured with min 0, max 1 |
| Revision isolation | Only the latest secure API revision active, receiving 100% of traffic |

### 11.10 Cloud End-to-End Execution

Test: 99% one-day parametric VaR for a EUR 1 million portfolio with 2% daily volatility.

| Metric | Observed result |
| --- | --- |
| Expected mathematical result | EUR 46,526.96 |
| Agent answer | Approximately EUR 46,527 |
| Specialist sequence | Regulatory → Risk |
| Specialist executions | 2 |
| First internal cloud request duration | 32.46 seconds |
| Authenticated public request server duration | 9.571 seconds |
| Authenticated public request client duration | 10.00 seconds |

The cloud logs confirmed a successful `calculate_var` MCP tool invocation with the requested portfolio value, volatility and confidence level. The public client response included specialist traces and historical Basel citations. Citation accuracy and the regulatory interpretation have not yet been independently validated.

The two latency observations are individual requests, not a controlled benchmark. Cold starts, model latency and routing decisions can affect performance. Actual scale-to-zero behavior and cold-start latency remain to be measured.

### 11.11 Day 6–7 validation

- A six-case numerical baseline from historical chat outputs passed five cases at the chosen tolerances (83.33%). A 99% ES response of EUR 52,000 failed against the theoretical EUR 53,304.28. These are historical observations, not a controlled rerun or a general accuracy claim.
- The structured `/calc` workflow and professional report template were developed to address numerical rewriting and internal-context leakage.
- Local Docker v4: MCP and API health checks passed, the frontend started, and an approved report was recovered and downloaded after container recreation using a named SQLite volume.
- AMD64 backend and frontend images were built; dependency checks passed and `/app/.env` was absent from both. This is not a complete secret scan.
- Final Azure update was reported successful during the learning session. Full per-case cloud logs, exact pytest pass count, RAG metrics and latency/token reductions are not recorded here; no unverified performance gains are claimed.

## 12. Current Limitations and Future Improvements

- This is a single-user educational prototype, not a production banking or compliance system.
- Regulatory retrieval uses a historical 2019 Basel publication. Page-level labels are incomplete; citations require independent verification.
- Ordinary chat retains the original Supervisor workflow and may produce incorrect calculations or unnecessary tool calls. Fast routing and token tracking are experimental, not enabled by default in the web application.
- `/calc` and `/report` use a structured LLM extractor followed by validated Python calculations. Extraction may still be incorrect; commands require complete parameters and support only the implemented models and horizons. No automatic fallback to the general Agent is provided for unsupported commands.
- Report storage and approval status are persistent in local SQLite with a Docker named volume. The cloud SQLite file is on ephemeral container storage; replica replacement can erase it. No cloud durability or multi-replica guarantee is claimed.
- Conversation memory and legacy LangGraph checkpoints remain in memory. The v4 repository does not persist complete graph state or chat sessions.
- The v4 API uses a shared Bearer token and the frontend uses a single password account. There is no per-user report ownership, enterprise identity, login rate limiting or durable audit log. Internal ingress is not a substitute for application authorization.
- API keys and storage connection strings are still used for some Azure data-plane services. Managed Identity is used for registry pulls.
- Prompt instructions alone cannot guarantee resistance to injection. Deterministic validation and approval checks are limited to the supported workflows.
- The professional report template supports English portfolio risk reports; it does not render arbitrary LaTeX or general regulatory narratives. Regenerated reports may have a different generation timestamp.
- Benchmarks have small datasets; model judge scores are not independent expert validation. Token estimates exclude unobserved retries, embeddings and infrastructure costs.
- The health endpoint checks liveness rather than full dependency readiness. No load-test or production SLA is claimed.
- Deployment scripts are environment-specific examples rather than portable IaC. Replace resource names and endpoints for your own subscription. Do not publish live credentials or sensitive reports.

### Future Improvements

- Durable cloud database (for example PostgreSQL), persistent LangGraph checkpoints and per-user authorization.
- Blob-backed report storage, stable report versioning, audit trails and retention policies.
- Microsoft Entra ID, Key Vault, managed data-plane identities, rate limiting and secret rotation.
- Automatic ingestion from Blob Storage, larger labeled RAG datasets and citation validation.
- Integration of measured routing and token optimizations into production-oriented workflows, structured conversation state and extraction regression tests.
- CI/CD, observability, load testing and systematic security testing.

## 13. Disclaimer

This project is developed for educational and research purposes. It is not intended for production financial decision-making, investment advice or regulatory compliance certification.

Financial calculations are based on simplified mathematical assumptions. Regulatory information is retrieved from a historical Basel publication and may not reflect current applicable requirements. AI-generated answers, citations and reports must be independently verified before professional use. Human approval in the prototype does not constitute independent regulatory or financial validation.

## 14. Author

Jiajun Wang

- MSc in Quantitative Finance — Université Paris-Saclay
- MSc in Mathematical Engineering — Sorbonne Université

Areas of interest: Quantitative Finance, Financial Risk Management, Mathematical Modelling, Generative AI, AI Engineering, RAG, Agentic AI and Cloud Computing.
