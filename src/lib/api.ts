import { SimulationConfig, SimulationResult } from '@/types/simulation';

const API_BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');

export const runSimulation = async (config: SimulationConfig): Promise<SimulationResult> => {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}/run_simulation`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
  } catch {
    throw new Error(`Cannot reach the simulation API at ${API_BASE}. Start the FastAPI service and check VITE_API_URL.`);
  }

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = payload?.detail || payload?.message || `HTTP ${response.status}`;
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
  }
  return payload as SimulationResult;
};
