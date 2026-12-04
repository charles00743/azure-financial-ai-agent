
# Azure Financial AI Agent

An end-to-end learning project focused on building and deploying
a financial AI agent using Azure OpenAI, LangChain, LangGraph,
Retrieval-Augmented Generation (RAG), and modern cloud technologies.

The project combines quantitative finance, financial risk management,
LLM-based reasoning, automated tool execution, and financial regulatory
document retrieval.

The implementation progressively evolves from native Python API calls
to a cloud-based financial AI agent capable of performing quantitative
calculations and retrieving regulatory information with source citations.

## 1. Project Objectives

- Build an AI agent from scratch using the OpenAI Python SDK.
- Integrate large language models deployed on Microsoft Azure.
- Implement function calling and automated tool execution.
- Develop multi-turn conversation and memory management.
- Build custom agent workflows using LangChain and LangGraph.
- Understand the mathematical foundations of embeddings and vector search.
- Implement RAG pipelines from scratch and with LangChain.
- Build a financial regulatory knowledge base using Azure AI Search.
- Store and manage original PDF documents using Azure Blob Storage.
- Integrate quantitative financial tools and regulatory retrieval.
- Implement MCP and multi-agent architectures.
- Deploy the application to Azure.

## 2. Technology Stack

### Programming and AI Frameworks

- Python
- OpenAI Python SDK
- LangChain
- LangGraph
- Pydantic
- JSON Schema
- NumPy
- PyPDF

### Azure Cloud Services

- Microsoft Foundry
- Azure OpenAI
- GPT-4.1-mini
- text-embedding-3-small
- Azure AI Search
- Azure Blob Storage

### Information Retrieval

- Retrieval-Augmented Generation (RAG)
- Text Embeddings
- Cosine Similarity
- Exact Vector Search
- Approximate Nearest Neighbor Search (ANN)
- HNSW
- BM25
- Reciprocal Rank Fusion (RRF)
- Hybrid Search
- Metadata Filtering
- Document Chunking

### Planned Technologies

- Model Context Protocol (MCP)
- Multi-Agent Systems
- FastAPI
- Docker
- Azure Container Apps
- Automated Testing and Evaluation
- CI/CD

## 3. Learning Roadmap

| Day | Topic | Status |
| --- | --- | --- |
| 1 | Azure OpenAI and Function Calling | Completed |
| 2 | AI Agents, Memory, LangChain and LangGraph | Completed |
| 3 | RAG, Azure AI Search and Azure Blob Storage | Completed |
| 4 | MCP and Multi-Agent Systems | Planned |
| 5 | API Development and Azure Deployment | Planned |
| 6 | Financial AI Agent Integration | Planned |
| 7 | Evaluation and Documentation | Planned |

## 4. Implemented Features

### 4.1 Azure OpenAI Integration

- Model deployment on Microsoft Foundry.
- Connection through the OpenAI Python SDK.
- GPT-4.1-mini integration.
- text-embedding-3-small integration.
- Prompt engineering and API configuration.
- Token usage monitoring.
- Native function calling.
- Batch embedding generation.

### 4.2 AI Agent Development

- Automatic tool selection.
- Multiple financial calculation tools.
- Iterative agent execution loops.
- Multi-turn conversation memory.
- Conversation isolation using Thread ID.
- Automatic JSON Schema generation.
- Parallel tool calling.
- Integration of financial calculation and regulatory retrieval tools.

### 4.3 LangChain

- ChatOpenAI integration.
- Tool definition using the @tool decorator.
- Tool binding using bind_tools().
- Agent creation using create_agent().
- Memory management with InMemorySaver.
- PDF loading using PyPDFLoader.
- Standardized Document objects.
- RecursiveCharacterTextSplitter.
- OpenAIEmbeddings.
- InMemoryVectorStore.
- Retriever interfaces.

### 4.4 LangGraph

- StateGraph and MessagesState.
- State, Nodes and Edges.
- Conditional routing.
- State reducers and message aggregation.
- ToolNode and tools_condition.
- Cyclic agent workflows.
- Checkpoint-based memory management.
- Financial and regulatory tool orchestration.

### 4.5 Retrieval-Augmented Generation (RAG)

- Keyword-based document retrieval.
- Text embedding generation.
- Cosine similarity calculation from scratch.
- Exact vector search.
- Top-K document retrieval.
- PDF text extraction and preprocessing.
- Fixed-size text chunking with overlap.
- Recursive text chunking.
- Document metadata extraction.
- Local vector indexing.
- Native Python RAG pipeline.
- LangChain-based RAG pipeline.
- Context augmentation.
- Grounded answer generation.
- Source filename and PDF page citations.

### 4.6 Azure AI Search

- Cloud search service configuration.
- Azure Search SDK integration.
- Search index and schema creation.
- 1536-dimensional vector fields.
- HNSW vector index configuration.
- Batch document ingestion.
- URL-safe Base64 document identifiers.
- Persistent cloud-based vector storage.
- Keyword search using BM25.
- Vector search using HNSW.
- Hybrid search using RRF.
- Metadata filtering using OData expressions.
- Comparison of different retrieval methods.
- Separation of indexing and query pipelines.

### 4.7 Azure Blob Storage

- Azure Storage Account configuration.
- Private container management.
- BlobServiceClient integration.
- PDF document upload and download.
- Cloud document listing.
- Binary file handling.
- SHA-256 file integrity verification.
- Persistent storage of original regulatory documents.

### 4.8 Financial RAG Agent

The integrated LangGraph agent combines quantitative financial
calculation tools with a cloud-based regulatory knowledge base.

Its capabilities include:

- Answering general financial questions.
- Performing quantitative risk calculations.
- Pricing European options.
- Retrieving Basel and FRTB regulatory information.
- Extracting regulatory parameters from retrieved documents.
- Combining regulatory knowledge with financial calculations.
- Maintaining portfolio information across conversation turns.
- Providing document-based source citations.
- Handling multiple tool calls within an agent workflow.

## 5. Financial and Regulatory Tools

The agent currently supports three quantitative finance tools
and one regulatory knowledge retrieval tool.

### 5.1 Value at Risk (VaR)

Calculate one-day parametric VaR under the assumption
of normally distributed returns with zero mean.

Formula:

$$
VaR_{\alpha} = V\sigma\Phi^{-1}(\alpha)
$$

Where:

- V: Portfolio value.
- Sigma: Daily portfolio volatility.
- Alpha: Confidence level.
- Phi: Standard normal cumulative distribution function.

### 5.2 Expected Shortfall (ES)

Estimate the expected loss in the tail beyond the VaR threshold
under a continuous normal loss distribution.

Formula:

$$
ES_{\alpha} =
V\sigma
\frac{\phi(\Phi^{-1}(\alpha))}{1-\alpha}
$$

Where phi is the standard normal probability density function.

### 5.3 Black-Scholes Option Pricing

Calculate European call and put option prices
under the Black-Scholes framework without dividends.

European call:

$$
C = S_0\Phi(d_1)-Ke^{-rT}\Phi(d_2)
$$

European put:

$$
P = Ke^{-rT}\Phi(-d_2)-S_0\Phi(-d_1)
$$

With:

$$
d_1 =
\frac{\ln(S_0/K)+(r+\sigma^2/2)T}
{\sigma\sqrt{T}}
$$

$$
d_2 = d_1-\sigma\sqrt{T}
$$

### 5.4 Regulatory Search Tool

Retrieve relevant financial regulatory information
from Azure AI Search using hybrid search.

Supported topics include:

- Basel III.
- Fundamental Review of the Trading Book (FRTB).
- Market risk capital requirements.
- Expected Shortfall.
- Internal Models Approach (IMA).
- Liquidity horizons.
- Backtesting requirements.
- Profit and Loss Attribution (PLA).

The tool returns relevant document excerpts together
with source filenames, PDF page numbers and chunk metadata.

## 6. System Architecture

### 6.1 Financial AI Agent Architecture

```mermaid
graph TD
    A[User Input] --> B[LangGraph Agent]
    B --> C[Azure OpenAI GPT-4.1-mini]
    C --> D{Tool Call Required?}

    D -->|Financial Calculation| E[Financial Tools]
    D -->|Regulatory Question| F[Regulatory Search Tool]
    D -->|No Tool Required| G[Final Answer]

    E --> E1[Value at Risk]
    E --> E2[Expected Shortfall]
    E --> E3[Black-Scholes]

    E1 --> C
    E2 --> C
    E3 --> C

    F --> H[Azure Embedding Model]
    H --> I[Azure AI Search]
    I --> J[Retrieved Documents and Metadata]
    J --> C

    K[InMemorySaver] <--> B
```

### 6.2 Document Indexing Pipeline

```mermaid
graph TD
    A[Original Basel PDF] --> B[Document Loading]
    B --> C[Text Cleaning]
    C --> D[Document Chunking]
    D --> E[Metadata Extraction]
    E --> F[Azure OpenAI Embeddings]
    F --> G[Azure AI Search Index]

    A --> H[Azure Blob Storage]

    G --> I[Text and Metadata]
    G --> J[1536-dimensional Vectors]
    G --> K[HNSW Index]
```

Azure Blob Storage preserves the original PDF document.

The current indexing pipeline reads the local PDF file.
Automated ingestion directly from Blob Storage is planned.

### 6.3 Hybrid Search Pipeline

```mermaid
graph TD
    A[User Question] --> B[Keyword Query]
    A --> C[Query Embedding]

    B --> D[BM25 Keyword Search]
    C --> E[HNSW Vector Search]

    D --> F[Reciprocal Rank Fusion]
    E --> F

    F --> G[Top-K Relevant Documents]
    G --> H[Context Augmentation]
    H --> I[Azure OpenAI GPT]
    I --> J[Answer with Source Citations]
```

## 7. Project Structure

```text
azure-financial-ai-agent/
├── 01_azure_llm/
│   ├── main.py
│   └── agent.py
│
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
│
├── 03_rag/
│   ├── data/
│   │   └── basel_market_risk.pdf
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
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The original PDF is stored locally and in Azure Blob Storage.
It is excluded from the public GitHub repository.

Each learning module contains standalone examples demonstrating
specific AI engineering concepts and their implementation.

## 8. Installation

### 8.1 Clone the Repository

```bash
git clone https://github.com/charles00743/azure-financial-ai-agent.git
cd azure-financial-ai-agent
```

### 8.2 Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 8.3 Install Dependencies

```bash
pip install -r requirements.txt
```

### 8.4 Configure Environment Variables

```bash
cp .env.example .env
```

Fill in the Azure service credentials and deployment
information in the .env file.

### 8.5 Download the Regulatory PDF

Create the local document directory:

```bash
mkdir -p 03_rag/data
```

Download the following publication from the
Bank for International Settlements (BIS):

Minimum capital requirements for market risk,
January 2019, revised February 2019.

Official source:

https://www.bis.org/bcbs/publ/d457.pdf

Save the document as:

```text
03_rag/data/basel_market_risk.pdf
```

The document is a historical regulatory publication
used for educational purposes.

### 8.6 Configure Azure Resources

The complete cloud-based RAG implementation requires:

- An Azure OpenAI resource.
- A GPT-4.1-mini model deployment.
- A text-embedding-3-small model deployment.
- An Azure AI Search service.
- An Azure Storage Account.
- A private Blob Storage container.

Azure services may incur usage or infrastructure costs.

## 9. Environment Variables

### Azure OpenAI

```env
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_DEPLOYMENT=gpt-4.1-mini
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small
AZURE_AI_PROJECT_ENDPOINT=your_project_endpoint
```

### Azure AI Search

```env
AZURE_SEARCH_ENDPOINT=your_search_endpoint
AZURE_SEARCH_API_KEY=your_search_api_key
AZURE_SEARCH_INDEX_NAME=basel-risk-index
```

### Azure Blob Storage

```env
AZURE_STORAGE_CONNECTION_STRING=your_connection_string
AZURE_STORAGE_CONTAINER=regulatory-documents
```

All credentials are managed through environment variables.

Never commit real API keys, connection strings or other
sensitive credentials to GitHub.

## 10. Usage

Run all commands from the project root directory.

### 10.1 Azure OpenAI Fundamentals

Test the Azure OpenAI connection:

```bash
python 01_azure_llm/main.py
```

Run native function calling:

```bash
python 01_azure_llm/agent.py
```

### 10.2 AI Agent Development

Run the native multi-tool agent:

```bash
python 02_agent_development/multi_agent.py
```

Run the LangChain agent with memory:

```bash
python 02_agent_development/lc_memory_agent.py
```

Run the custom LangGraph agent:

```bash
python 02_agent_development/lg_agent.py
```

### 10.3 RAG Fundamentals

Test text embeddings:

```bash
python 03_rag/embedding_demo.py
```

Compare cosine similarity:

```bash
python 03_rag/similarity_demo.py
```

Run exact vector search:

```bash
python 03_rag/vector_search.py
```

Process PDF documents:

```bash
python 03_rag/document_loader.py
```

### 10.4 Local RAG

Run the native Python RAG pipeline:

```bash
python 03_rag/local_rag.py
```

Run the LangChain RAG pipeline:

```bash
python 03_rag/langchain_rag.py
```

### 10.5 Azure AI Search

Test the Azure Search connection:

```bash
python 03_rag/azure_search_demo.py
```

Create the cloud search index:

```bash
python 03_rag/create_search_index.py
```

Generate embeddings and upload document chunks:

```bash
python 03_rag/upload_search_documents.py
```

Compare keyword, vector and hybrid search:

```bash
python 03_rag/search_comparison.py
```

Run the cloud-based RAG pipeline:

```bash
python 03_rag/azure_rag.py
```

The index creation and document ingestion steps are
required during initial setup or document updates.
They do not need to be repeated for every query.

### 10.6 Azure Blob Storage

Test PDF upload, listing and download:

```bash
python 03_rag/blob_storage.py
```

Verify file integrity:

```bash
shasum -a 256 03_rag/data/basel_market_risk.pdf
shasum -a 256 03_rag/data/downloaded_basel_market_risk.pdf
```

Remove the downloaded duplicate after verification
to prevent duplicate document ingestion.

```bash
rm 03_rag/data/downloaded_basel_market_risk.pdf
```

### 10.7 Integrated Financial RAG Agent

Run the complete financial AI agent:

```bash
python 03_rag/rag_agent.py
```

Example questions:

```text
Explain Value at Risk.

My portfolio is worth 1 million euros
with daily volatility of 2%.

Calculate my 99% one-day VaR and Expected Shortfall.

What confidence level is used for Expected Shortfall
under the Basel internal models approach?

Retrieve the Basel ES confidence level and calculate
the one-day parametric Expected Shortfall for my portfolio.

Price a European call with S=100, K=100,
T=1, r=5% and volatility=20%.
```

Conversation commands:

- reset: Start a new conversation.
- exit: Terminate the application.

## 11. Experimental Results

### 11.1 Quantitative Financial Calculations

Portfolio assumptions:

- Portfolio value: EUR 1,000,000
- Daily volatility: 2%
- Return distribution: Normal
- Expected daily return: Zero
- Risk horizon: One day

| Confidence Level | Parametric VaR | Parametric ES |
| --- | ---: | ---: |
| 95% | EUR 32,897.07 | EUR 41,254.26 |
| 97.5% | EUR 39,199.28 | EUR 46,756.06 |
| 99% | EUR 46,526.96 | EUR 53,304.28 |

### 11.2 Black-Scholes Option Pricing

European call option parameters:

- Spot price: 100
- Strike price: 100
- Time to maturity: 1 year
- Risk-free rate: 5%
- Volatility: 20%

Calculated option price: 10.4506

### 11.3 Regulatory Knowledge Base

| Parameter | Value |
| --- | --- |
| Source document | Basel Market Risk Standard |
| Publication year | 2019 |
| Original PDF size | 1,345,132 bytes |
| Fixed-size document chunks | 514 |
| Chunk size | 1,000 characters |
| Chunk overlap | 200 characters |
| Embedding model | text-embedding-3-small |
| Vector dimensions | 1,536 |
| Vector algorithm | HNSW |
| Keyword ranking | BM25 |
| Hybrid ranking | RRF |
| Final Top-K | 5 |
| Vector search candidates | 20 |

### 11.4 Regulatory Question Answering

Example question:

> What confidence level is used for Expected Shortfall
> under the Basel internal models approach?

Retrieved regulatory parameter:

- Confidence level: 97.5%.
- Confidence type: One-tailed.
- Document: basel_market_risk.pdf.
- PDF page: 95.
- Regulatory paragraph: MAR33.3.

Both the native Python RAG pipeline and the LangChain RAG
pipeline successfully retrieved relevant excerpts and
returned the same confidence level.

### 11.5 Combined Regulatory Retrieval and Calculation

The integrated agent was tested on a task requiring both
regulatory information retrieval and quantitative calculation.

The agent:

1. Retrieved the Basel Expected Shortfall confidence level.
2. Used the portfolio information from conversation memory.
3. Called the Expected Shortfall calculation tool.
4. Generated an answer with the financial result
   and regulatory source reference.

Result:

- Portfolio value: EUR 1,000,000.
- Daily volatility: 2%.
- Retrieved confidence level: 97.5%.
- One-day parametric ES: approximately EUR 46,756.

This is an illustrative parametric ES calculation,
not a complete FRTB regulatory capital calculation.

### 11.6 Blob Storage Validation

Successfully tested:

- PDF upload.
- Cloud document listing.
- PDF download.
- SHA-256 file integrity verification.

The original and downloaded PDF files produced
identical SHA-256 hashes, confirming file integrity.

### 11.7 Retrieval Methods

The project implements and compares three search approaches:

| Method | Algorithm | Main Purpose |
| --- | --- | --- |
| Keyword Search | BM25 | Exact financial terminology |
| Vector Search | HNSW | Semantic similarity |
| Hybrid Search | RRF | Combined keyword and semantic retrieval |

A systematic quantitative evaluation of retrieval quality
is planned for the evaluation phase.

## 12. Current Limitations and Future Improvements

### Current Limitations

- Conversation memory is stored in memory and is lost
  when the application terminates.
- The regulatory knowledge base uses a historical
  Basel publication rather than a continuously updated source.
- Fixed-size and recursive chunking may not fully preserve
  complex financial tables and mathematical formulas.
- Retrieval and citation accuracy require further evaluation.
- Strict sequential tool execution is not yet enforced
  for tasks with dependent tool calls.
- Blob Storage ingestion is not yet automated.
- Azure authentication currently uses API keys
  and storage connection strings.
- The current implementation is a single-agent system
  with multiple tools.

### Future Improvements

- Model Context Protocol server and client integration.
- Multi-agent orchestration.
- Supervisor and specialist agent architectures.
- Deterministic execution of dependent tool calls.
- Human-in-the-loop workflows.
- Automated document ingestion from Azure Blob Storage.
- Support for additional Basel and EBA regulatory documents.
- Advanced document processing and table extraction.
- Retrieval reranking and relevance filtering.
- Automated citation validation.
- Persistent conversation memory.
- Microsoft Entra ID and Managed Identity authentication.
- REST API development with FastAPI.
- Docker containerization.
- Azure Container Apps deployment.
- Automated testing and agent evaluation.
- Retrieval accuracy, latency and token cost benchmarking.
- CI/CD integration.

## 13. Disclaimer

This project is developed for educational and research purposes.

It is not intended for production financial decision-making,
investment advice or regulatory compliance certification.

Financial calculations are based on simplified mathematical
assumptions and should not be interpreted as complete
regulatory capital calculations.

Regulatory information is retrieved from a historical
Basel publication and may not reflect the latest
applicable regulatory requirements.

All AI-generated answers and source citations should
be independently verified before professional use.

## 14. Author

Jiajun Wang

- MSc in Quantitative Finance - Université Paris-Saclay
- MSc in Mathematical Engineering - Sorbonne Université

Areas of interest:

- Quantitative Finance
- Financial Risk Management
- Mathematical Modelling
- Generative AI
- AI Engineering
- Large Language Models
- Retrieval-Augmented Generation
- Cloud Computing
- Financial Technology
