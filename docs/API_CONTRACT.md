# API Contract: Current Prototype and V2 Direction

**Status:** Current-state inventory plus proposed contract decisions. This document does not authorize changes to simulation mathematics or endpoint behavior.

## 1. Scope and contract status

The current API is a FastAPI prototype. The contract below is based on the implementation in `simulation_agent/api.py`, `simulation_agent/engine.py`, and the frontend client/types on the repository branch where this document was prepared.

- **Current contract** describes what the checked-in code accepts and returns.
- **V2 direction** records interface requirements to review after the mathematical model is approved.
- Proposed fields and semantics are not implemented and must not be presented as existing functionality.

## 2. Current API

Base URL is configured in the frontend with `VITE_API_URL`; the frontend falls back to `http://localhost:8000`.

### 2.1 `POST /run_simulation`

A hidden-schema compatibility alias, `POST /run-simulation`, also maps to the same handler.

Request body:

| Field | Type | Current validation | Notes |
|---|---|---|---|
| `initial_corpus` | number | >= 0 | Starting portfolio value. Currency/unit is not declared by the API. |
| `annual_contribution` | number | >= 0 | Annual contribution. |
| `annual_spending` | number | >= 0 | Annual spending. |
| `current_age` | integer | 18 to 70 | Must be lower than `retirement_age`. |
| `retirement_age` | integer | 19 to 90 | Must be greater than `current_age`. |
| `mean_return` | number | > -0.99 and < 1.0 | Decimal return input, e.g. 0.10 means 10%. |
| `volatility` | number | >= 0 and < 1.0 | Decimal standard-deviation input, e.g. 0.15 means 15%. |
| `simulations` | integer | 101 to 100,000 | Number of Monte Carlo paths. |
| `end_age` | integer or null | No explicit field bound | Accepted by validation but currently unused by the engine. |

All listed request fields except `end_age` are required. Pydantic's generated OpenAPI schema is the authoritative runtime validation surface.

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

Response body:

| Field | Type | Meaning in current implementation |
|---|---|---|
| `rsc` | number | Alias for the current engine's success probability. |
| `success_probability` | number | Fraction of paths with a positive corpus at retirement age. |
| `final_values` | number[] | One ending corpus value per path at retirement age. |
| `survival_curve` | number[] | Positive-corpus fraction at the initial age and after each simulated year. Length is `retirement_age - current_age + 1`. |
| `rsc_label` | string | Resilience label from the API's thresholds. |
| `interpretation` | string | Explanatory text associated with the label. |
| `successful_simulations` | integer | Number of paths with positive corpus at retirement age. |
| `total_simulations` | integer | Number of paths requested. |

Current label thresholds are 0.80, 0.65, and 0.50. These are presentation categories, not calibrated risk grades.

### 2.2 Experimental behavioral routes

Both routes accept the base request fields plus `penalty_amount` (number >= 0).

- `POST /behavioral-event`
- `POST /behavioral-impact`

Current implementation subtracts `penalty_amount` from the initial corpus **and adds the same amount to annual contribution**. This is not a neutral one-time penalty: it changes both the initial balance and recurring contribution. The behavior is economically questionable and is documented here only to describe the current code. These routes are experimental and should not be relied on as a valid financial model.

The code checks whether the penalty exceeds the initial corpus by raising a plain `ValueError`. That is not converted into a deliberate client error response in the current handler and may surface as HTTP 500. This needs correction before the routes can be treated as stable API.

`/behavioral-impact` returns:

- `before_commitment_fine`: baseline simulation result.
- `after_commitment_fine`: adjusted simulation result.
- `impact.rsc_change`: adjusted minus baseline RSC.
- `impact.success_probability_change`: adjusted minus baseline success probability.

`/behavioral-event` returns the simulation result fields plus `message`, `penalty_amount`, `updated_rsc`, and `updated_success_probability`.

### 2.3 Validation and errors

- Invalid request fields and age-order validation are handled by FastAPI/Pydantic and normally return HTTP 422 with a `detail` payload.
- The frontend client extracts `detail` or `message` from non-2xx responses, but the UI currently replaces some errors with generic toast text.
- A network failure is converted by the frontend client into a message containing the configured API base URL.
- The behavioral penalty-over-corpus check currently raises an unhandled `ValueError`; do not assume it returns 422.

### 2.4 Current model behavior relevant to API consumers

The engine currently:
1. Simulates `retirement_age - current_age` annual periods.
2. Draws independent normal returns for each path and year, clipping returns below -100%.
3. Applies return, then adds annual contribution and subtracts annual spending in every simulated year.
4. Floors each path's corpus at zero.
5. Counts paths with positive corpus at retirement age as successful.

Consequently, the current engine is an **accumulation-period prototype**, not a full retirement decumulation simulator. Spending is currently applied during the working period too. `end_age` is accepted but ignored. There is no post-retirement withdrawal phase in this implementation.

## 3. Frontend contract observations

The frontend's `SimulationConfig` TypeScript interface includes `end_age`, plus optional `delta_contribution` and `life_event_shock` fields. The current API model does not declare the latter two fields as inputs. Depending on Pydantic configuration, undeclared fields may be ignored rather than acted upon; they must not be treated as supported API features.

The frontend's `SimulationResult` interface currently declares only six fields and omits `successful_simulations` and `total_simulations`, which the API returns. The frontend does not currently use those omitted fields.

The UI risk presets are 5%/8%, 7%/12%, and 10%/18%. They are hard-coded interface presets, not evidence-based forecasts or recommendations.

## 4. V2 contract direction (proposed, not implemented)

The V2 API should be designed only after the model specification is approved. The following are interface principles, not a finalized schema:

1. **Explicit phases:** distinguish accumulation inputs from retirement withdrawals and terminal age.
2. **Unambiguous age convention:** state whether the terminal age is the age at which the plan ends or the age of the final withdrawal. Prefer documenting a terminal age and defining withdrawals at ages `retirement_age` through `end_age - 1`.
3. **Explicit units:** define monetary units/currency, whether values are today's purchasing-power rupees or nominal rupees, and whether returns/contribution growth are nominal or real.
4. **Named assumptions:** expose inflation, fees, contribution growth, return mean, return volatility, and their conventions. Avoid silently changing existing field meanings.
5. **Reproducibility:** accept an optional seed and return the effective seed and simulation count.
6. **Outcome semantics:** distinguish full-plan success probability from terminal corpus distribution and any conditional-survivor statistics. Failed paths should not disappear from unconditional outcome summaries.
7. **Stable errors:** use consistent 4xx responses for invalid user input, structured error codes/messages, and avoid unhandled validation exceptions.
8. **Versioning:** use a versioned route (for example, `/v2/simulations`) or another explicit compatibility strategy rather than silently changing `/run_simulation` semantics.
9. **Response metadata:** return model/version identifiers and the effective assumptions so results can be reproduced and interpreted.
10. **No behavioral endpoint in core v2** unless its economics and semantics are independently specified and reviewed.

### Candidate V2 request shape (illustrative only)

This is a discussion aid, not an approved schema:

```json
{
  "currency": "INR",
  "initial_portfolio": 5000000,
  "annual_contribution": 300000,
  "annual_withdrawal": 600000,
  "current_age": 25,
  "retirement_age": 60,
  "terminal_age": 90,
  "return_assumptions": {
    "distribution": "lognormal_gross_return",
    "mean_nominal_return": 0.10,
    "nominal_return_volatility": 0.15
  },
  "inflation_rate": 0.06,
  "annual_fee_rate": 0.0,
  "real_contribution_growth_rate": 0.0,
  "simulations": 10000,
  "seed": 2027
}
```

Names, defaults, bounds, distribution parameterization, and the treatment of fees remain subject to model review. The example must not be copied into production as an approved contract.

### Candidate V2 response shape (illustrative only)

- `model_version`
- `effective_assumptions`
- `seed`
- `simulations`
- `success_probability`
- `successful_simulations`
- `failure_count`
- `terminal_portfolio_distribution` (with explicitly named unconditional and/or conditional summaries)
- `survival_curve` (with explicit age indexing and failure semantics)

The exact fields and percentile conventions require joint review.

## 5. Decisions required before implementation

| Decision | Current state | Required decision |
|---|---|---|
| Currency and value basis | Not encoded | Confirm INR and today's-rupee/real versus nominal input convention. |
| End-age meaning | Accepted but ignored | Confirm terminal-age convention and last withdrawal age. |
| Return distribution | Normal simple returns, clipped below -100% | Approve the proposed lognormal gross-return formulation or choose another model. |
| Inflation | Not modeled | Confirm deterministic annual inflation input and default policy. |
| Fees | Not modeled | Define fee rate and whether applied multiplicatively to gross returns. |
| Contribution timing | Current engine adds after return | Confirm contribution timing in the approved model. |
| Withdrawal timing | No retirement withdrawals | Confirm beginning-of-retirement-year withdrawal timing. |
| Failure definition | Corpus <= 0 at annual step | Define inability to pay a scheduled withdrawal and permanent path failure. |
| Seed | Not exposed; global NumPy RNG | Define seed type, generator, and reproducibility guarantee. |
| Behavioral routes | Experimental and economically questionable | Remove, quarantine, or redesign after independent specification. |
| Error schema | Default FastAPI errors plus unhandled ValueError path | Approve stable error envelope and status mapping. |
| Score labels | Current API thresholds differ from previous UI thresholds | Decide whether labels remain descriptive or are removed from the API. |

## 6. Implementation gate

Do not implement the V2 request/response schema until the model owner has approved the mathematical specification and the joint review has resolved the decisions above. Then update the API, TypeScript types, frontend client, OpenAPI examples, and contract tests together.
