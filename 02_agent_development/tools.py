
import math
from statistics import NormalDist

normal = NormalDist()


def calculate_var(portfolio_value, volatility, confidence):
    if portfolio_value < 0 or volatility < 0:
        raise ValueError("Invalid portfolio value or volatility")

    if not 0.5 < confidence < 1:
        raise ValueError("Invalid confidence level")

    z = normal.inv_cdf(confidence)

    return round(portfolio_value * volatility * z, 2)


def calculate_es(portfolio_value, volatility, confidence):
    if portfolio_value < 0 or volatility < 0:
        raise ValueError("Invalid portfolio value or volatility")

    if not 0.5 < confidence < 1:
        raise ValueError("Invalid confidence level")

    z = normal.inv_cdf(confidence)

    es = (
        portfolio_value
        * volatility
        * normal.pdf(z)
        / (1 - confidence)
    )

    return round(es, 2)


def calculate_option_price(S, K, T, r, sigma, option_type):
    if min(S, K, T, sigma) <= 0:
        raise ValueError("S, K, T and sigma must be positive")

    d1 = (
        math.log(S / K)
        + (r + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    if option_type == "call":
        price = (
            S * normal.cdf(d1)
            - K * math.exp(-r * T) * normal.cdf(d2)
        )

    elif option_type == "put":
        price = (
            K * math.exp(-r * T) * normal.cdf(-d2)
            - S * normal.cdf(-d1)
        )

    else:
        raise ValueError("Invalid option type")

    return round(price, 4)


risk_parameters = {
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
}


tools = [
    {
        "type": "function",
        "name": "calculate_var",
        "description": "Calculate one-day parametric VaR assuming normal returns and zero mean.",
        "parameters": risk_parameters,
        "strict": True
    },
    {
        "type": "function",
        "name": "calculate_es",
        "description": "Calculate one-day Expected Shortfall assuming normal returns and zero mean.",
        "parameters": risk_parameters,
        "strict": True
    },
    {
        "type": "function",
        "name": "calculate_option_price",
        "description": "Price a non-dividend-paying European option using Black-Scholes.",
        "parameters": {
            "type": "object",
            "properties": {
                "S": {
                    "type": "number",
                    "description": "Current underlying price"
                },
                "K": {
                    "type": "number",
                    "description": "Strike price"
                },
                "T": {
                    "type": "number",
                    "description": "Time to maturity in years"
                },
                "r": {
                    "type": "number",
                    "description": "Annual risk-free rate as a decimal"
                },
                "sigma": {
                    "type": "number",
                    "description": "Annual volatility as a decimal"
                },
                "option_type": {
                    "type": "string",
                    "enum": ["call", "put"]
                }
            },
            "required": [
                "S", "K", "T", "r",
                "sigma", "option_type"
            ],
            "additionalProperties": False
        },
        "strict": True
    }
]
tool_registry = {
    "calculate_var": calculate_var,
    "calculate_es": calculate_es,
    "calculate_option_price": calculate_option_price
}
