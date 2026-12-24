# RetireWise 2.0
### Monte Carlo retirement-plan resilience simulator

<p align="center">
  <strong>Explore retirement-plan resilience through probabilistic simulations, not a single-point prediction.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=black">
  <img alt="TypeScript" src="https://img.shields.io/badge/Language-TypeScript-3178C6?logo=typescript&logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/Simulation-NumPy-013243?logo=numpy&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/Status-Active%20Development-orange">
</p>

RetireWise 2.0 is a personal engineering project exploring how retirement plans behave under uncertain market returns, changing savings habits, and spending assumptions. It combines a React-based interactive experience with a Python simulation API and a Monte Carlo engine.

The central idea is simple: **a retirement plan should be explored across many possible paths, not judged by one optimistic forecast.**

---

## At a glance

- **Problem:** Retirement projections based on fixed returns can hide uncertainty and downside risk.
- **Approach:** Generate multiple market-return paths and measure how many retain a positive portfolio through the modeled accumulation period.
- **Output:** A resilience score, success probability, final portfolio outcomes, and a survival curve.
- **Focus:** Making assumptions visible and scenario exploration understandable.

## Features

| Capability | What it does |
|---|---|
| Retirement scenario inputs | Configure starting corpus, annual contributions, spending, ages, expected return, and volatility. |
| Monte Carlo simulation | Runs multiple independent annual return paths using the configured assumptions. |
| Resilience score | Summarizes the share of modeled paths that retain a positive corpus at the target retirement age. |
| Survival curve | Shows the fraction of simulation paths with a positive corpus at each modeled age. |
| Outcome distribution | Returns the final corpus from each simulation path for analysis and visualization. |
| Behavioral scenario endpoints | Provides API routes for exploring commitment-adjustment scenarios; this area remains experimental. |

## How it works

1. The frontend collects the user's financial and market assumptions.
2. The API validates the request and passes it to the simulation engine.
3. The engine samples annual returns from a normal distribution using the configured mean and volatility.
4. Each path updates the portfolio using the modeled return, contribution, and spending.
5. The API returns the success rate, final values, and survival curve for the interface to present.

The current engine models the period from the user's current age **through the target retirement age**. Although the request schema accepts `end_age`, the current calculation does not yet simulate the post-retirement withdrawal phase. That is a known limitation, not a feature to quietly pretend exists.

## Architecture

```mermaid
flowchart LR
    A[React + TypeScript UI] -->|JSON request| B[FastAPI]
    B --> C[Pydantic validation]
    C --> D[NumPy Monte Carlo engine]
    D --> E[Simulation results]
    E --> B
    B -->|JSON response| A
```

### Technology

| Layer | Tools |
|---|---|
| Frontend | React 18, TypeScript, Vite |
| UI and charts | Tailwind CSS, shadcn/ui components, Recharts |
| API | Python, FastAPI, Pydantic |
| Numerical engine | NumPy |
| Development | npm, Python virtual environment, Uvicorn |

## Run locally

### Prerequisites

- Node.js and npm
- Python 3.10 or newer
- Git

### 1. Clone the repository

```bash
git clone https://github.com/jasmon-labs/retirewise-simulator.git
cd retirewise-simulator
```

### 2. Start the simulation API

In Terminal 1:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn simulation_agent.api:app --reload --host 127.0.0.1 --port 8000
```

API documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 3. Start the frontend

In Terminal 2:

```bash
npm install
npm run dev
```

Open the local URL printed by Vite (the configured development port may vary).

### Frontend API configuration

The frontend reads `VITE_API_URL`. If it is not set, the API client defaults to `http://localhost:8000`.

For a deployed frontend, set `VITE_API_URL` to the public HTTPS base URL of the deployed FastAPI service, then rebuild and redeploy the frontend. A locally running API is not reachable by visitors to a hosted website.

## API reference

Interactive request schemas are available at `/docs` when the API is running. See [API contract documentation](docs/API_CONTRACT.md) for the checked-in endpoint/request/response inventory and the clearly separated, proposed V2 direction.

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/run_simulation` | Run a base retirement simulation |
| `POST` | `/behavioral-event` | Run an experimental commitment-adjustment scenario |
| `POST` | `/behavioral-impact` | Compare baseline and adjusted scenarios |

Example request:

```json
{
  "initial_corpus": 5000000,
  "annual_contribution": 300000,
  "annual_spending": 600000,
  "current_age": 25,
  "retirement_age": 60,
  "mean_return": 0.10,
  "volatility": 0.15,
  "simulations": 1000,
  "end_age": 85
}
```

The response includes `rsc`, `success_probability`, `successful_simulations`, `total_simulations`, `final_values`, and `survival_curve`. The score and probability are fractions from 0 to 1.

## Modeling assumptions and limitations

This is an evolving educational prototype, not validated financial-planning software.

- Annual returns are sampled independently from a normal distribution.
- The current engine models accumulation only, from current age to retirement age.
- Contributions and spending are applied once per simulated year.
- The current model does not fully represent inflation, taxes, fees, asset allocation, changing return regimes, or correlated market events.
- The behavioral endpoints are experimental and need further economic review and testing.
- Results are sensitive to assumptions and should not be interpreted as forecasts or guarantees.

See [Model assumptions](docs/MODEL_ASSUMPTIONS.md) and [Architecture](docs/ARCHITECTURE.md) for more detail.

## Roadmap

- [ ] Model the post-retirement withdrawal phase through a configurable end age.
- [ ] Add inflation-aware spending and real-return reporting.
- [ ] Make simulation runs reproducible with an optional random seed.
- [ ] Add tests for engine calculations, API validation, and frontend/API contracts.
- [ ] Rework and validate behavioral-event assumptions.
- [ ] Add deployment configuration and a public demo once the API is hosted.
- [ ] Add representative screenshots and a short walkthrough.

## Project ownership

RetireWise 2.0 began in a hackathon setting and is being continued and maintained as an independent project by **Jasmon**. The project is under active redevelopment. The current committed engine is an accumulation-only prototype; a full retirement-withdrawal model is planned but is not yet implemented.

- **Maintainer:** [@jasmon-labs](https://github.com/jasmon-labs)
- **Repository:** [jasmon-labs/retirewise-simulator](https://github.com/jasmon-labs/retirewise-simulator)

## Disclaimer

RetireWise 2.0 is an educational engineering project. It does not provide investment, tax, or retirement advice. Simulated outcomes are dependent on simplified assumptions and are not guarantees of future performance.
