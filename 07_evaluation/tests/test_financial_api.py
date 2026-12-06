import pytest

from fastapi.testclient import TestClient

from financial_api import app


# 1. Create an API test client
@pytest.fixture
def client():

    with TestClient(app) as test_client:
        yield test_client


# 2. Test health endpoint
def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


# 3. Test VaR endpoint
def test_var_endpoint(client):

    payload = {
        "portfolio_value": 1_000_000,
        "volatility": 0.02,
        "confidence": 0.99,
    }

    response = client.post(
        "/calculate/var",
        json=payload,
    )

    assert response.status_code == 200

    assert isinstance(response.json(), dict)


# 4. Test ES endpoint
def test_es_endpoint(client):

    payload = {
        "portfolio_value": 1_000_000,
        "volatility": 0.02,
        "confidence": 0.99,
    }

    response = client.post(
        "/calculate/es",
        json=payload,
    )

    assert response.status_code == 200

    assert isinstance(response.json(), dict)


# 5. Test invalid financial parameters
@pytest.mark.parametrize(
    "payload",
    [
        {
            "portfolio_value": -1000,
            "volatility": 0.02,
            "confidence": 0.99,
        },
        {
            "portfolio_value": 1_000_000,
            "volatility": -0.02,
            "confidence": 0.99,
        },
        {
            "portfolio_value": 1_000_000,
            "volatility": 0.02,
            "confidence": 1.5,
        },
        {
            "portfolio_value": 1_000_000,
            "volatility": 0.02,
            "confidence": 1.0,
        },
        {
            "portfolio_value": 1_000_000,
            "volatility": 0.02,
            "confidence": 0.4,
        },
        {
            "portfolio_value": 1_000_000,
            "volatility": 0.02,
        },
    ],
)
def test_invalid_var_parameters(client, payload):

    response = client.post(
        "/calculate/var",
        json=payload,
    )

    assert response.status_code == 422


# 6. Test unexpected input fields
def test_unexpected_input_field(client):

    payload = {
        "portfolio_value": 1_000_000,
        "volatility": 0.02,
        "confidence": 0.99,
        "unexpected_field": 123,
    }

    response = client.post(
        "/calculate/var",
        json=payload,
    )

    assert response.status_code == 422


# 7. Test option pricing endpoint
def test_option_endpoint(client):

    payload = {
        "S": 100,
        "K": 100,
        "T": 1,
        "r": 0.05,
        "sigma": 0.2,
        "option_type": "call",
    }

    response = client.post(
        "/calculate/option",
        json=payload,
    )

    assert response.status_code == 200


# 8. Test invalid option type
def test_invalid_option_type(client):

    payload = {
        "S": 100,
        "K": 100,
        "T": 1,
        "r": 0.05,
        "sigma": 0.2,
        "option_type": "invalid",
    }

    response = client.post(
        "/calculate/option",
        json=payload,
    )

    assert response.status_code == 422


# 9. Test unknown endpoint
def test_unknown_endpoint(client):

    response = client.get("/unknown-endpoint")

    assert response.status_code == 404