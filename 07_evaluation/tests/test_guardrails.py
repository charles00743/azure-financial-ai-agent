import pytest

from pydantic import ValidationError

from financial_guardrails import (
    FinancialRequest,
    execute_calculation,
    format_answer,
)


# 1. Test deterministic ES calculation
def test_guarded_es():

    request = FinancialRequest(
        task="es",
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
        holding_period_days=1,
    )

    result = execute_calculation(request)

    assert result["status"] == "success"

    assert result["metrics"][
        "Expected Shortfall"
    ] == pytest.approx(53304.28, abs=0.01)


# 2. Test the final formatted answer
def test_formatted_es_answer():

    request = FinancialRequest(
        task="es",
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
        holding_period_days=1,
    )

    answer = format_answer(
        execute_calculation(request)
    )

    assert "53,304.28" in answer

    assert "52,000" not in answer


# 3. Test missing parameters
def test_missing_parameters():

    request = FinancialRequest(
        task="var",
        confidence=0.99,
        holding_period_days=1,
    )

    result = execute_calculation(request)

    assert result["status"] == "missing_parameters"

    assert set(result["missing_parameters"]) == {
        "portfolio_value",
        "volatility",
    }


# 4. Test invalid confidence levels
@pytest.mark.parametrize(
    "confidence",
    [0, 0.5, 1, 1.5, -0.99],
)
def test_invalid_confidence(confidence):

    with pytest.raises(ValidationError):

        FinancialRequest(
            task="var",
            portfolio_value=1_000_000,
            volatility=0.02,
            confidence=confidence,
            holding_period_days=1,
        )


# 5. Test unsupported holding periods
def test_unsupported_horizon():

    request = FinancialRequest(
        task="es",
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
        holding_period_days=10,
    )

    result = execute_calculation(request)

    assert result["status"] == "unsupported"


# 6. Test unsupported task routing
def test_unsupported_task():

    request = FinancialRequest(task="other")

    result = execute_calculation(request)

    assert result["status"] == "unsupported"