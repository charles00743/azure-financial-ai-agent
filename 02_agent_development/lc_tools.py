from langchain_core.tools import tool
from tools import calculate_var
import json
from tools import calculate_es, calculate_option_price
from typing import Literal


@tool
def var_tool(
    portfolio_value: float,
    volatility: float,
    confidence: float
) -> float:
    """Calculate one-day parametric VaR in EUR."""

    return calculate_var(
        portfolio_value,
        volatility,
        confidence
    )

@tool
def es_tool(
    portfolio_value: float,
    volatility: float,
    confidence: float
) -> float:
    """Calculate one-day Expected Shortfall in EUR.
    Volatility and confidence must be decimals.
    """
    return calculate_es(
        portfolio_value,
        volatility,
        confidence
    )


@tool
def option_tool(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    option_type: Literal["call", "put"]
) -> float:
    """Price a European option using Black-Scholes.
    T is in years. r and sigma are annual decimals.
    """
    return calculate_option_price(
        S, K, T, r, sigma, option_type
    )

if __name__ == "__main__":

    print("Name:", var_tool.name)

    print("Description:", var_tool.description)

    print(
        json.dumps(
            var_tool.args_schema.model_json_schema(),
            indent=2
        )
    )

    result = var_tool.invoke({
        "portfolio_value": 1000000,
        "volatility": 0.02,
        "confidence": 0.99
    })

    print("Result:", result)