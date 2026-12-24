"""Contract tests for the current API request model.

These tests intentionally cover request validation and error mapping. They do
not claim that the current accumulation-only simulation is mathematically valid.
"""
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from simulation_agent.api import SimulationInput, app


def valid_payload() -> dict:
    return {
        "initial_corpus": 5_000_000,
        "annual_contribution": 600_000,
        "annual_spending": 960_000,
        "current_age": 30,
        "retirement_age": 55,
        "mean_return": 0.07,
        "volatility": 0.12,
        "simulations": 1_000,
        "end_age": 95,
    }


def test_valid_simulation_input_is_accepted():
    data = SimulationInput(**valid_payload())

    assert data.current_age == 30
    assert data.retirement_age == 55
    assert data.end_age == 95


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("initial_corpus", -1),
        ("annual_contribution", -1),
        ("annual_spending", -1),
        ("current_age", 17),
        ("retirement_age", 18),
        ("mean_return", -1.0),
        ("mean_return", 1.0),
        ("volatility", -0.01),
        ("volatility", 1.0),
        ("simulations", 100),
        ("simulations", 100_001),
    ],
)
def test_invalid_field_bounds_are_rejected(field, value):
    payload = valid_payload()
    payload[field] = value

    with pytest.raises(ValidationError):
        SimulationInput(**payload)


def test_retirement_age_must_exceed_current_age():
    payload = valid_payload()
    payload["retirement_age"] = payload["current_age"]

    with pytest.raises(ValidationError, match="retirement_age must be greater than current_age"):
        SimulationInput(**payload)


@pytest.mark.parametrize("endpoint", ["/behavioral-event", "/behavioral-impact"])
def test_penalty_above_initial_corpus_returns_structured_422(endpoint):
    payload = {**valid_payload(), "penalty_amount": 5_000_001}
    response = TestClient(app).post(endpoint, json=payload)

    assert response.status_code == 422
    assert response.json()["detail"] == {
        "code": "penalty_exceeds_initial_corpus",
        "message": "penalty_amount cannot exceed initial_corpus",
    }
