"""Contract tests for the current API request model.

These tests intentionally cover only existing request validation. They do not
claim that the current accumulation-only simulation is mathematically valid.
"""
import pytest
from pydantic import ValidationError

from simulation_agent.api import SimulationInput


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
