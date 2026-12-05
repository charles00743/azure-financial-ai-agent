
import sys

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict


# 1. Configure project module paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT / "02_agent_development")
)


# 2. Import existing financial functions
from tools import (
    calculate_var,
    calculate_es,
    calculate_option_price
)


# 3. Initialize FastAPI application
app = FastAPI(
    title="Financial Risk API",
    description="REST API for quantitative financial calculations",
    version="1.0.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)


# 4. Define risk calculation request
class RiskRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    portfolio_value: float = Field(
        gt=0,
        description="Portfolio value in monetary units"
    )

    volatility: float = Field(
        ge=0,
        description="Daily volatility as a decimal"
    )

    confidence: float = Field(
        gt=0.5,
        lt=1,
        description="Confidence level as a decimal"
    )


# 5. Define option pricing request
class OptionRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    S: float = Field(
        gt=0,
        description="Current spot price"
    )

    K: float = Field(
        gt=0,
        description="Strike price"
    )

    T: float = Field(
        gt=0,
        description="Time to maturity in years"
    )

    r: float = Field(
        description="Annual risk-free rate"
    )

    sigma: float = Field(
        gt=0,
        description="Annual volatility"
    )

    option_type: Literal["call", "put"]


# 6. Define response models
class VaRResponse(BaseModel):

    portfolio_value: float
    volatility: float
    confidence: float
    var: float
    horizon_days: int = 1
    model: str = "Parametric Normal VaR"


class ESResponse(BaseModel):

    portfolio_value: float
    volatility: float
    confidence: float
    expected_shortfall: float
    horizon_days: int = 1
    model: str = "Parametric Normal ES"


class OptionResponse(BaseModel):

    option_type: Literal["call", "put"]
    option_price: float
    model: str = "Black-Scholes"


# 7. Health check endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "financial-risk-api"
    }


# 8. Value at Risk endpoint
@app.post(
    "/calculate/var",
    response_model=VaRResponse
)
def var_endpoint(request: RiskRequest):

    try:

        result = calculate_var(
            request.portfolio_value,
            request.volatility,
            request.confidence
        )

        return VaRResponse(
            portfolio_value=request.portfolio_value,
            volatility=request.volatility,
            confidence=request.confidence,
            var=result
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc


# 9. Expected Shortfall endpoint
@app.post(
    "/calculate/es",
    response_model=ESResponse
)
def es_endpoint(request: RiskRequest):

    try:

        result = calculate_es(
            request.portfolio_value,
            request.volatility,
            request.confidence
        )

        return ESResponse(
            portfolio_value=request.portfolio_value,
            volatility=request.volatility,
            confidence=request.confidence,
            expected_shortfall=result
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc


# 10. Black-Scholes pricing endpoint
@app.post(
    "/calculate/option",
    response_model=OptionResponse
)
def option_endpoint(request: OptionRequest):

    try:

        result = calculate_option_price(
            **request.model_dump()
        )

        return OptionResponse(
            option_type=request.option_type,
            option_price=result
        )

    except (ValueError, OverflowError) as exc:

        raise HTTPException(
            status_code=400,
            detail="Invalid option pricing parameters."
        ) from exc
