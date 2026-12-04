
import sys
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer

# 1. Configure project module paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "02_agent_development")
)

sys.path.insert(
    0,
    str(PROJECT_ROOT / "03_rag")
)

# 2. Import existing financial functions
from tools import (
    calculate_var as var,
    calculate_es as es,
    calculate_option_price as option_price
)

# 3. Import existing Azure retrieval functions
from azure_rag import retrieve, build_context

# 4. Initialize MCP server
mcp = MCPServer("Financial Risk MCP Server")


# 5. Register Value at Risk tool
@mcp.tool()
def calculate_var(
    portfolio_value: float,
    volatility: float,
    confidence: float
) -> float:
    """
    Calculate one-day parametric Value at Risk under
    the normal distribution assumption with zero mean.

    portfolio_value: Portfolio value in monetary units.
    volatility: Daily volatility as a decimal.
    confidence: Confidence level as a decimal.
    """

    return var(
        portfolio_value,
        volatility,
        confidence
    )


# 6. Register Expected Shortfall tool
@mcp.tool()
def calculate_es(
    portfolio_value: float,
    volatility: float,
    confidence: float
) -> float:
    """
    Calculate one-day parametric Expected Shortfall
    under the normal distribution assumption.

    portfolio_value: Portfolio value in monetary units.
    volatility: Daily volatility as a decimal.
    confidence: Confidence level as a decimal.
    """

    return es(
        portfolio_value,
        volatility,
        confidence
    )


# 7. Register Black-Scholes pricing tool
@mcp.tool()
def calculate_option_price(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    option_type: Literal["call", "put"]
) -> float:
    """
    Calculate European option prices using the
    Black-Scholes model without dividends.

    S: Current spot price.
    K: Strike price.
    T: Time to maturity in years.
    r: Annual risk-free rate as a decimal.
    sigma: Annual volatility as a decimal.
    option_type: European call or put.
    """

    return option_price(
        S,
        K,
        T,
        r,
        sigma,
        option_type
    )


# 8. Register regulatory retrieval tool
@mcp.tool()
def search_regulation(query: str) -> str:
    """
    Search the historical Basel market risk regulatory
    knowledge base using Azure AI Search hybrid retrieval.

    Use this tool for Basel III, FRTB, Expected Shortfall
    requirements, liquidity horizons, backtesting,
    and market risk capital requirements.

    Returns relevant excerpts with source filenames
    and PDF page numbers.
    """

    documents = retrieve(query)

    if not documents:
        return "No regulatory documents were retrieved."

    return build_context(documents)


# 9. Start the financial MCP server
if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000
    )
