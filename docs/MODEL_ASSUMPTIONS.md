# Model assumptions and limitations

This note describes the current implementation, not an idealized future design.

## Current calculation

The engine simulates the period from `current_age` to `retirement_age`.

For each simulation path and year:

1. Draw an annual return from a normal distribution with the configured mean and volatility.
2. Apply the return to the current corpus.
3. Add the annual contribution and subtract annual spending.
4. Floor the resulting corpus at zero.

A path is counted as successful if its corpus is positive at the target retirement age. The resilience score (`rsc`) and `success_probability` are currently the same fraction: successful paths divided by total paths.

## Important limitations

- Annual return draws are independent and normally distributed.
- The model does not currently simulate the post-retirement period. The API accepts an optional `end_age` field, but the current engine does not use it.
- Inflation, taxes, fees, asset allocation, and changing market regimes are not modeled in this calculation.
- Contributions and spending are applied once per simulated year using the same values throughout the modeled period.
- The behavioral endpoints are experimental. Their assumptions should be reviewed before interpreting their outputs as a realistic behavioral-finance model.
- No claim of financial or actuarial validation is made.

## Interpretation

Outputs are scenario-analysis results under the inputs and assumptions supplied. They are not predictions, guarantees, or personalized financial advice.
