import numpy as np


def run_dmc_simulation(
    initial_corpus: float,
    annual_contribution: float,
    annual_spending: float,
    current_age: int,
    retirement_age: int,
    mean_return: float,
    volatility: float,
    simulations: int
):
    """Run annual Monte Carlo paths from the current age through retirement.

    Contributions are added and spending is withdrawn once per simulated year.
    A path succeeds when its corpus remains positive at retirement_age.
    The survival curve reports the fraction of paths with a positive corpus
    at each simulated age.
    """
    if simulations <= 0:
        raise ValueError("simulations must be greater than zero")
    if retirement_age <= current_age:
        raise ValueError("retirement_age must be greater than current_age")
    if initial_corpus < 0 or annual_contribution < 0 or annual_spending < 0:
        raise ValueError("corpus, contributions, and spending cannot be negative")
    if volatility < 0:
        raise ValueError("volatility cannot be negative")

    years = retirement_age - current_age
    # Shape: simulations x years. Independent annual normal-return draws.
    returns = np.random.normal(mean_return, volatility, size=(simulations, years))
    returns = np.maximum(returns, -0.999999)

    corpus = np.full(simulations, float(initial_corpus), dtype=np.float64)
    survival_curve = [float(np.mean(corpus > 0))]
    for year in range(years):
        corpus = corpus * (1.0 + returns[:, year])
        corpus = np.maximum(0.0, corpus + annual_contribution - annual_spending)
        survival_curve.append(float(np.mean(corpus > 0)))

    successful = corpus > 0
    success_probability = float(np.mean(successful))
    final_values = corpus.tolist()

    return {
        "rsc": success_probability,
        "success_probability": success_probability,
        "successful_simulations": int(np.sum(successful)),
        "total_simulations": int(simulations),
        "final_values": final_values,
        "survival_curve": survival_curve,
    }
