import math

import pytest

from tools import (
    calculate_var,
    calculate_es,
    calculate_option_price,
)


# 1. Test Value at Risk
def test_var_99_percent():

    result = calculate_var(
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
    )

    assert result == pytest.approx(
        46526.96,
        abs=0.01,
        rel=0,
    )


# 2. Test Expected Shortfall
def test_es_99_percent():

    result = calculate_es(
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
    )

    assert result == pytest.approx(
        53304.28,
        abs=0.01,
        rel=0,
    )


# 3. Test Black-Scholes call pricing
def test_black_scholes_call():

    result = calculate_option_price(
        S=100,
        K=100,
        T=1,
        r=0.05,
        sigma=0.2,
        option_type="call",
    )

    assert result == pytest.approx(
        10.4506,
        abs=0.001,
        rel=0,
    )


# 4. Test Black-Scholes put pricing
def test_black_scholes_put():

    result = calculate_option_price(
        S=100,
        K=100,
        T=1,
        r=0.05,
        sigma=0.2,
        option_type="put",
    )

    assert result == pytest.approx(
        5.5735,
        abs=0.001,
        rel=0,
    )


# 5. Test Expected Shortfall parametrically
@pytest.mark.parametrize(
    "portfolio_value, volatility, confidence, expected",
    [
        (1_000_000, 0.02, 0.99, 53304.28),
        (1_000_000, 0.03, 0.99, 79956.43),
        (1_000_000, 0.02, 0.975, 46756.06),
    ],
)
def test_es_parameterized(
    portfolio_value,
    volatility,
    confidence,
    expected,
):

    result = calculate_es(
        portfolio_value=portfolio_value,
        volatility=volatility,
        confidence=confidence,
    )

    assert result == pytest.approx(
        expected,
        abs=0.02,
        rel=0,
    )


# 6. Test zero volatility
def test_zero_volatility():

    var = calculate_var(1_000_000, 0, 0.99)

    es = calculate_es(1_000_000, 0, 0.99)

    assert var == 0

    assert es == 0


# 7. Test ES greater than VaR
@pytest.mark.parametrize(
    "confidence",
    [0.95, 0.975, 0.99, 0.999],
)
def test_es_greater_than_var(confidence):

    var = calculate_var(
        1_000_000,
        0.02,
        confidence,
    )

    es = calculate_es(
        1_000_000,
        0.02,
        confidence,
    )

    assert es > var


# 8. Test portfolio value linearity
def test_var_linearity():

    var_1 = calculate_var(
        1_000_000,
        0.02,
        0.99,
    )

    var_2 = calculate_var(
        2_000_000,
        0.02,
        0.99,
    )

    assert var_2 == pytest.approx(
        2 * var_1,
        abs=0.02,
        rel=0,
    )


# 9. Test volatility monotonicity
def test_var_volatility_monotonicity():

    low_risk = calculate_var(
        1_000_000,
        0.01,
        0.99,
    )

    high_risk = calculate_var(
        1_000_000,
        0.03,
        0.99,
    )

    assert high_risk > low_risk


# 10. Test put-call parity
def test_put_call_parity():

    S = 100
    K = 100
    T = 1
    r = 0.05
    sigma = 0.2

    call = calculate_option_price(
        S, K, T, r, sigma, "call"
    )

    put = calculate_option_price(
        S, K, T, r, sigma, "put"
    )

    theoretical_value = S - K * math.exp(-r * T)

    assert call - put == pytest.approx(
        theoretical_value,
        abs=0.001,
        rel=0,
    )