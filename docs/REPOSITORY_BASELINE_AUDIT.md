# Repository Baseline Audit

**Repository:** [jasmon-labs/retirewise-simulator](https://github.com/jasmon-labs/retirewise-simulator)  
**Audited ref:** `main`  
**Baseline commit:** `ba60c305c9bbd719b8d512927f53a63cb0f13b66`  
**Scope:** Read-only inspection of repository structure, simulation engine, API, frontend contract, and existing documentation.  
**Important:** This is a source inspection, not a runtime test report. No application code was executed as part of this audit.

## Executive summary

The current repository is an accumulation-only prototype, despite accepting an `end_age` field and presenting retirement-oriented outputs. The Python engine does not model post-retirement withdrawals. It also applies annual spending during every accumulation year. The frontend has additional assumptions and presentation logic that are not fully aligned with the backend. The existing documentation does disclose several of these limitations, but the user-facing product still presents a retirement safety score and risk-profile presets that require careful rework.

No source files were changed during the inspection.

## Verified findings

### 1. Simulation engine

File: `simulation_agent/engine.py`

- The simulation horizon is `retirement_age - current_age`; `end_age` is not passed to the engine.
- Each year's return is sampled from a normal distribution using `np.random.normal(mean_return, volatility, ...)`.
- Return draws are independent across simulated years in the implementation.
- Returns are floored at `-0.999999`, rather than using a distribution with an explicitly defined gross-return domain.
- The update is effectively: apply return to corpus, add annual contribution, subtract annual spending, then floor at zero.
- Spending is therefore deducted during the working/accumulation period as well as before retirement. This conflicts with the frontend label "Monthly Spending (Retirement)".
- Success means the final corpus is strictly positive at the retirement-age horizon. No retirement withdrawal phase or post-retirement success criterion exists.
- Randomness is not controlled by an input seed; the engine uses NumPy's global random state.

### 2. API contract and validation

File: `simulation_agent/api.py`

- `SimulationInput` accepts `end_age`, but the `simulate()` function does not pass it to the engine.
- The API exposes `/run_simulation` and an undocumented alias `/run-simulation`.
- Two behavioural routes remain exposed: `/behavioral-event` and `/behavioral-impact`.
- The behavioural routes reduce initial corpus by a penalty and add the same amount to annual contribution. Since the added amount is an annual contribution, this changes a one-time penalty into a recurring contribution stream.
- The behavioural impact route invokes the baseline and adjusted simulations separately without a shared random-shock matrix or explicit seed. Its reported difference can therefore include Monte Carlo sampling noise.
- The penalty check raises a plain `ValueError`; the source does not explicitly translate this into a deliberate client-facing 4xx response.
- API-level RSC interpretation thresholds are 80%, 65%, and 50%.

### 3. Frontend contract and assumptions

Files: `src/components/SimulatorForm.tsx`, `src/types/simulation.ts`, `src/pages/Index.tsx`, `src/components/RSCDisplay.tsx`, `src/components/SurvivalChart.tsx`

- The form labels contribution and spending as monthly, then multiplies each by 12 before sending annual values.
- The spending label explicitly says "(Retirement)", but the current engine deducts spending in every simulated year.
- The form hardcodes `end_age: 95`, but the current backend ignores it.
- The default risk profiles are hardcoded as 5%/8%, 7%/12%, and 10%/18% mean/volatility pairs. No supporting source or methodology is provided in the inspected code.
- The advanced inputs use percentages and convert them to decimal fractions before sending.
- Frontend RSC display thresholds are 85%, 70%, and 50%, which differ from the API's 80%, 65%, and 50%.
- The frontend sets `lastConfig` before the request succeeds. If a later request fails, the previous result may remain visible alongside the newly submitted configuration/ages.
- The "retire 5 years earlier" scenario subtracts five from retirement age without checking whether the resulting age remains greater than current age. The API will reject an invalid age combination.
- Scenario runs do not use common random numbers, so small reported changes can be mixed with sampling noise.

### 4. Documentation and metadata

Files: `README.md`, `docs/MODEL_ASSUMPTIONS.md`, `docs/ARCHITECTURE.md`, `index.html`, `.gitignore`, `requirements.txt`

- README and model-assumptions documentation correctly disclose that the current engine is accumulation-only and does not model post-retirement withdrawals.
- README describes the engine as using independent normal annual returns, consistent with the current source.
- README lists behavioural routes as experimental, consistent with the API still exposing them.
- `index.html` still contains the default "Lovable App" title, description, author, social metadata, and image.
- `.gitignore` does not include Python virtual environments, bytecode, or common Python test/cache artefacts.
- The repository root contains a tracked `.venv` directory. It should be untracked in a dedicated hygiene change, without rewriting history, and the ignore rules should be updated.
- `requirements.txt` lists packages without version pins. Reproducible Python environments are therefore not fully specified by this file alone.
- `simulation_agent/config.py` contains example values but is not imported by the inspected engine/API path.
- `simulation_agent/behavioral.py` calls the engine with a keyword signature that does not match the current engine and reads a result key (`retirement_safety_score`) that the engine does not return. This module is not imported by the inspected API file, but it is stale and unsafe to treat as a working integration.

## Important distinctions

- This report verifies source-level behaviour. It does not establish runtime behaviour under every input.
- The report does not validate or endorse any financial-return assumptions.
- A successful frontend build or API response would not, by itself, establish mathematical correctness.
- The existing documentation's acknowledgement of accumulation-only behaviour is a useful disclosure, but it does not resolve the product/implementation mismatch.

## Recommended ownership

| Work item | Suggested owner | Reason |
|---|---|---|
| Mathematical model and return-distribution derivation | Claude, then joint review | Requires high-effort quantitative reasoning |
| Statistical test design | Claude, then joint review | Requires independent mathematical properties and tolerances |
| Engine implementation after spec approval | Claude or joint | Core model is high impact |
| Repository integration, API wiring, test execution | ChatGPT | Can be handled through direct repository inspection and verification |
| Frontend contract and presentation alignment | ChatGPT, with model review | Mostly integration and UX consistency |
| README, architecture and portfolio documentation | ChatGPT after implementation stabilizes | Must describe verified behaviour, not planned behaviour |
| Git hygiene and deployment checks | ChatGPT | Routine repository engineering |

## Next steps

1. Complete and jointly review the mathematical specification before changing the engine.
2. Define a precise terminal-age and withdrawal-index convention.
3. Replace accumulation-only success with a clearly defined full-retirement-horizon success event.
4. Introduce deterministic random-number handling and common random shocks for scenario comparisons.
5. Add deterministic, statistical, API-contract, and regression tests.
6. Align the frontend labels, inputs, outputs, and interpretation with the approved model.
7. Remove obsolete behavioural functionality and untrack generated environment artefacts in separate, reviewable changes.
8. Update documentation only after the implemented model and tests support the claims.
