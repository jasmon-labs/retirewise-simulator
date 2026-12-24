from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator

from simulation_agent.engine import run_dmc_simulation

app = FastAPI(title="RetireWise: Retirement Resilience Simulator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SimulationInput(BaseModel):
    initial_corpus: float = Field(ge=0)
    annual_contribution: float = Field(ge=0)
    annual_spending: float = Field(ge=0)
    current_age: int = Field(ge=18, le=70)
    retirement_age: int = Field(gt=18, le=90)
    mean_return: float = Field(gt=-0.99, lt=1.0)
    volatility: float = Field(ge=0, lt=1.0)
    simulations: int = Field(gt=100, le=100000)
    end_age: int | None = None

    @model_validator(mode="after")
    def validate_ages(self):
        if self.retirement_age <= self.current_age:
            raise ValueError("retirement_age must be greater than current_age")
        return self


class BehavioralEventInput(SimulationInput):
    penalty_amount: float = Field(ge=0)


def interpret_rsc(rsc: float):
    if rsc >= 0.80:
        return {"label": "Very Resilient", "message": "Most modeled paths retain a positive corpus through the target age."}
    if rsc >= 0.65:
        return {"label": "Moderately Resilient", "message": "The plan survives in a majority of modeled paths, but remains exposed to adverse sequences."}
    if rsc >= 0.50:
        return {"label": "Vulnerable", "message": "A substantial share of modeled paths deplete the corpus before the target age."}
    return {"label": "High Risk", "message": "Most modeled paths deplete the corpus before the target age."}


def simulate(data: SimulationInput, initial_corpus=None, annual_contribution=None):
    result = run_dmc_simulation(
        initial_corpus=data.initial_corpus if initial_corpus is None else initial_corpus,
        annual_contribution=data.annual_contribution if annual_contribution is None else annual_contribution,
        annual_spending=data.annual_spending,
        current_age=data.current_age,
        retirement_age=data.retirement_age,
        mean_return=data.mean_return,
        volatility=data.volatility,
        simulations=data.simulations,
    )
    interpretation = interpret_rsc(result["rsc"])
    return {
        "rsc": result["rsc"],
        "success_probability": result["success_probability"],
        "final_values": result["final_values"],
        "survival_curve": result["survival_curve"],
        "rsc_label": interpretation["label"],
        "interpretation": interpretation["message"],
        "successful_simulations": result["successful_simulations"],
        "total_simulations": result["total_simulations"],
    }


@app.post("/run_simulation")
@app.post("/run-simulation", include_in_schema=False)
def run_simulation(data: SimulationInput):
    return simulate(data)


def validate_behavioral_penalty(data: BehavioralEventInput):
    if data.penalty_amount > data.initial_corpus:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "penalty_exceeds_initial_corpus",
                "message": "penalty_amount cannot exceed initial_corpus",
            },
        )


@app.post("/behavioral-event")
def behavioral_event(data: BehavioralEventInput):
    validate_behavioral_penalty(data)
    adjusted = simulate(
        data,
        initial_corpus=data.initial_corpus - data.penalty_amount,
        annual_contribution=data.annual_contribution + data.penalty_amount,
    )
    return {
        **adjusted,
        "message": "Commitment adjustment modeled",
        "penalty_amount": data.penalty_amount,
        "updated_rsc": adjusted["rsc"],
        "updated_success_probability": adjusted["success_probability"],
    }


@app.post("/behavioral-impact")
def behavioral_impact(data: BehavioralEventInput):
    validate_behavioral_penalty(data)
    before = simulate(data)
    after = simulate(
        data,
        initial_corpus=data.initial_corpus - data.penalty_amount,
        annual_contribution=data.annual_contribution + data.penalty_amount,
    )
    return {
        "before_commitment_fine": before,
        "after_commitment_fine": after,
        "impact": {
            "rsc_change": after["rsc"] - before["rsc"],
            "success_probability_change": after["success_probability"] - before["success_probability"],
        },
    }
