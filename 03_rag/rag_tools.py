
from langchain_core.tools import tool

from azure_rag import retrieve, build_context


@tool
def regulatory_search_tool(query: str) -> str:
    """
    Search the Basel market risk regulatory knowledge base.
    Use this tool for questions about Basel III, FRTB,
    regulatory requirements, liquidity horizons,
    backtesting and regulatory capital calculations.
    Returns relevant document excerpts with source references.
    """

    documents = retrieve(query)

    if not documents:
        return "No relevant regulatory documents were found."

    return build_context(documents)


if __name__ == "__main__":

    result = regulatory_search_tool.invoke({
        "query": "What confidence level is used for Expected Shortfall?"
    })

    print(result)
