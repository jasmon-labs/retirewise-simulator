# DMC-Sim — Dynamic Retirement Resilience Simulator

DMC-Sim is a retirement-planning simulation project that explores how long-term financial plans respond to uncertain market outcomes and human behavior.

Rather than relying on a single deterministic forecast, the project is structured around Monte Carlo-style scenario analysis and a behavioral finance layer for examining decisions such as overspending, missed contributions, and commitment mechanisms.

## What the project explores

- **Probabilistic retirement modeling:** representing market returns with assumptions for expected return and volatility.
- **Sequence-of-returns risk:** examining how the timing of market losses can affect a portfolio over a long horizon.
- **Behavioral finance:** modeling overspending, missed savings, and commitment mechanisms as changes to financial inputs.
- **Scenario comparison:** exploring how changes to savings, spending, retirement timing, and market assumptions can affect modeled outcomes.
- **Retirement Resilience Score (RSC):** a summary metric intended to communicate modeled plan resilience.

> The simulator is an educational project. Outputs depend on user-supplied assumptions and the implementation's modeling choices; they are not forecasts or guarantees.

## Application experience

The React interface provides:

- Retirement-plan inputs for corpus, contributions, spending, ages, and risk assumptions.
- A Retirement Safety/Resilience Score display.
- A survival-curve visualization.
- What-if scenario controls for savings, spending, retirement timing, and market shocks.

## Technology

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Recharts
- **Simulation API:** Python, FastAPI, Pydantic, NumPy

## Repository layout

```text
src/
  components/       # Retirement inputs, results, charts, scenario controls
  hooks/            # Simulation request state
  lib/              # API client and shared utilities
  pages/            # Main application page
  types/            # Simulation request and result types

simulation_agent/
  api.py            # FastAPI endpoints and request models
  engine.py         # Simulation engine
  behavioral.py     # Behavioral event logic
  config.py         # Default model assumptions
```

## Run locally

### 1. Frontend

Requirements: Node.js and npm.

```bash
npm install
npm run dev
```

### 2. Simulation API

Requirements: Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn simulation_agent.api:app --reload --port 8000
```

The frontend API client uses `VITE_API_URL` when provided and otherwise targets `http://localhost:8000`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/run_simulation` | Run a base retirement simulation |
| POST | `/behavioral-event` | Apply a commitment-penalty scenario |
| POST | `/behavioral-impact` | Compare baseline and adjusted scenarios |

The repository's frontend request contract and API endpoint names should be kept aligned when making further changes.

## Modeling notes and current limitations

This repository is an evolving prototype. Before relying on numerical output, review and test the simulation engine, API schemas, behavioral-event contract, and frontend request/response types together. In particular, verify that the Monte Carlo loop is the active calculation path and that returned metrics have consistent definitions and units.

The current implementation should not be treated as validated financial-planning software. Market returns, volatility, inflation, taxes, asset allocation, and spending behavior are simplifications unless explicitly modeled.

## Development context

DMC-Sim was developed in a hackathon setting and is being continued as an independently maintained project. The project page focuses on the system's problem, modeling approach, and implementation rather than its event origin.

## Disclaimer

DMC-Sim is for educational and simulation purposes only. It does not provide investment, tax, or retirement advice. Simulated outcomes are sensitive to assumptions and should not be interpreted as guarantees of future performance.
