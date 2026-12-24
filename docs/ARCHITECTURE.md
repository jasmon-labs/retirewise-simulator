# Architecture

RetireWise 2.0 is split into a browser-based interface and a Python API.

## Request lifecycle

1. The React application collects the scenario inputs.
2. The API client sends a JSON request to `POST /run_simulation`.
3. FastAPI validates the payload with Pydantic.
4. `simulation_agent/engine.py` generates a matrix of annual return draws with NumPy.
5. Each simulated portfolio is updated year by year.
6. The API calculates the proportion of paths with a positive corpus at the target retirement age and returns the final values and survival curve.
7. The frontend uses the response to render the score and visualizations.

## Main code areas

| Path | Responsibility |
|---|---|
| `src/components/` | Inputs, results, charts, and scenario controls |
| `src/hooks/` | Frontend simulation state and request lifecycle |
| `src/lib/api.ts` | HTTP client and API base URL |
| `src/types/simulation.ts` | Request and response types |
| `simulation_agent/api.py` | FastAPI routes, request validation, response shaping |
| `simulation_agent/engine.py` | NumPy Monte Carlo calculation |
| `simulation_agent/behavioral.py` | Behavioral-event logic |

## Deployment boundary

The frontend and API are separate services. In local development, the API listens on port 8000 and the Vite server prints its own local URL. In production, the API must be deployed to a publicly reachable HTTPS endpoint and the frontend must be built with `VITE_API_URL` pointing to that endpoint. CORS should be restricted to the actual frontend origin before production use.
