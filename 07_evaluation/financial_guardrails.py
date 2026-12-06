import sys
import math

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# 1. Configure project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "02_agent_development"),
)


# 2. Reuse deterministic financial tools
from tools import (
    calculate_var,
    calculate_es,
    calculate_option_price,
)


# 3. Define validated calculation parameters
class FinancialRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    task: Literal[
        "var",
        "es",
        "var_es",
        "option",
        "other",
    ]

    portfolio_value: float | None = Field(
        default=None,
        gt=0,
    )

    volatility: float | None = Field(
        default=None,
        ge=0,
    )

    confidence: float | None = Field(
        default=None,
        gt=0.5,
        lt=1,
    )

    holding_period_days: int | None = Field(
        default=None,
        gt=0,
    )

    S: float | None = Field(default=None, gt=0)

    K: float | None = Field(default=None, gt=0)

    T: float | None = Field(default=None, gt=0)

    r: float | None = None

    sigma: float | None = Field(
        default=None,
        gt=0,
    )

    option_type: Literal["call", "put"] | None = None


# 4. Identify missing financial parameters
def get_missing_parameters(request):

    if request.task in ["var", "es", "var_es"]:

        required = [
            "portfolio_value",
            "volatility",
            "confidence",
            "holding_period_days",
        ]

    elif request.task == "option":

        required = [
            "S", "K", "T", "r",
            "sigma", "option_type",
        ]

    else:

        return []

    return [
        field
        for field in required
        if getattr(request, field) is None
    ]


# 5. Execute validated financial calculations
def execute_calculation(request):

    if request.task == "other":

        return {
            "status": "unsupported",
            "message": "This request requires the general agent.",
        }

    missing = get_missing_parameters(request)

    if missing:

        return {
            "status": "missing_parameters",
            "missing_parameters": missing,
        }

    metrics = {}

    if request.task in ["var", "es", "var_es"]:

        if request.holding_period_days != 1:

            return {
                "status": "unsupported",
                "message": (
                    "Only one-day risk calculations "
                    "are supported."
                ),
            }

        arguments = {
            "portfolio_value": request.portfolio_value,
            "volatility": request.volatility,
            "confidence": request.confidence,
        }

        if request.task in ["var", "var_es"]:

            metrics["VaR"] = calculate_var(
                **arguments
            )

        if request.task in ["es", "var_es"]:

            metrics["Expected Shortfall"] = calculate_es(
                **arguments
            )

    elif request.task == "option":

        metrics["Option Price"] = calculate_option_price(
            S=request.S,
            K=request.K,
            T=request.T,
            r=request.r,
            sigma=request.sigma,
            option_type=request.option_type,
        )

    if not all(
        math.isfinite(value)
        for value in metrics.values()
    ):

        raise ValueError(
            "The calculation returned non-finite values."
        )

    return {
        "status": "success",
        "task": request.task,
        "parameters": request.model_dump(
            exclude_none=True
        ),
        "metrics": metrics,
    }


# 6. Format deterministic financial answers
def format_answer(result):

    status = result["status"]

    if status == "missing_parameters":

        missing = ", ".join(
            result["missing_parameters"]
        )

        return (
            f"Please provide the following "
            f"parameters: {missing}."
        )

    if status != "success":

        return result["message"]

    parameters = result["parameters"]

    lines = ["## Financial Calculation Results"]

    if result["task"] in ["var", "es", "var_es"]:

        lines.extend([
            "",
            f"- Portfolio value: "
            f"EUR {parameters['portfolio_value']:,.2f}",
            f"- Daily volatility: "
            f"{parameters['volatility']:.2%}",
            f"- Confidence level: "
            f"{parameters['confidence']:.2%}",
            "- Time horizon: One day",
            "",
        ])

        for name, value in result["metrics"].items():

            lines.append(
                f"- **{name}: EUR {value:,.2f}**"
            )

        lines.extend([
            "",
            "Assumptions: Normally distributed "
            "returns with zero mean.",
            "",
            "These are simplified parametric "
            "risk estimates, not regulatory "
            "capital calculations.",
        ])

    else:

        price = result["metrics"]["Option Price"]

        lines.extend([
            "",
            f"- Option type: {parameters['option_type']}",
            f"- Spot price: {parameters['S']}",
            f"- Strike price: {parameters['K']}",
            f"- Maturity: {parameters['T']} years",
            f"- Risk-free rate: {parameters['r']:.2%}",
            f"- Annual volatility: {parameters['sigma']:.2%}",
            "",
            f"- **Option Price: {price:,.4f}**",
            "",
            "Assumptions: European exercise, "
            "constant volatility and interest rate, "
            "and no dividends.",
        ])

    return "\n".join(lines)