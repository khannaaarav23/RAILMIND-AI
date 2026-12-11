import type {
  AnalyticsDemoResponse,
  CopilotDemoResponse,
  DisruptionDemoResponse,
  InspectionDemoResponse,
  NetworkResponse,
  SimulationResponse,
} from "../types/api";

export class ApiRequestError extends Error {
  readonly status: number | null;

  constructor(message: string, status: number | null = null) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

async function fetchJson<T>(url: string, signal?: AbortSignal): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, {
      method: "GET",
      headers: { Accept: "application/json" },
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    throw new ApiRequestError(
      "Could not reach the FastAPI backend via /api. Ensure uvicorn is running on http://127.0.0.1:8000.",
    );
  }

  if (!response.ok) {
    let detail = `HTTP ${response.status} ${response.statusText}`;
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string") {
        detail = body.detail;
      } else if (Array.isArray(body.detail) && body.detail.length > 0) {
        const first = body.detail[0] as { msg?: string };
        if (first?.msg) {
          detail = first.msg;
        }
      }
    } catch {
      // Keep status text when response body is not JSON.
    }
    throw new ApiRequestError(detail, response.status);
  }

  return (await response.json()) as T;
}

export function fetchNetwork(signal?: AbortSignal): Promise<NetworkResponse> {
  return fetchJson<NetworkResponse>("/api/v1/network", signal);
}

export function fetchSimulationDemo(signal?: AbortSignal): Promise<SimulationResponse> {
  return fetchJson<SimulationResponse>("/api/v1/simulation/demo", signal);
}

export function fetchDisruptionsDemo(signal?: AbortSignal): Promise<DisruptionDemoResponse> {
  return fetchJson<DisruptionDemoResponse>("/api/v1/disruptions/demo", signal);
}

export function fetchInspectionDemo(signal?: AbortSignal): Promise<InspectionDemoResponse> {
  return fetchJson<InspectionDemoResponse>("/api/v1/inspection/demo", signal);
}

export function fetchAnalyticsDemo(signal?: AbortSignal): Promise<AnalyticsDemoResponse> {
  return fetchJson<AnalyticsDemoResponse>("/api/v1/analytics/demo", signal);
}

export function askCopilotDemo(
  question: string,
  signal?: AbortSignal,
): Promise<CopilotDemoResponse> {
  const params = new URLSearchParams({ question });
  return fetchJson<CopilotDemoResponse>(`/api/v1/copilot/demo?${params.toString()}`, signal);
}
