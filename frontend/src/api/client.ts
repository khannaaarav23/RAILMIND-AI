import type {
  AnalyticsDemoResponse,
  CatalogTrainPageResponse,
  CopilotDemoResponse,
  DisruptionDemoResponse,
  DisruptionRunRequest,
  DisruptionScenarioResponse,
  InspectionDemoResponse,
  LoginResponse,
  NetworkResponse,
  StationCatalogDetailResponse,
  SignupRequest,
  SimulationResponse,
  TrainServiceResponse,
  UserResponse,
  UserRole,
} from "../types/api";

const TOKEN_KEY = "railmind.access-token";

export function getAccessToken(): string | null {
  return typeof window === "undefined" ? null : window.sessionStorage.getItem(TOKEN_KEY);
}

export function setAccessToken(token: string): void {
  window.sessionStorage.setItem(TOKEN_KEY, token);
}

export function clearAccessToken(): void {
  if (typeof window !== "undefined") {
    window.sessionStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiRequestError extends Error {
  readonly status: number | null;

  constructor(message: string, status: number | null = null) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

async function fetchJson<T>(
  url: string,
  signal?: AbortSignal,
  init: RequestInit = {},
  authenticated = true,
): Promise<T> {
  let response: Response;
  try {
    const token = authenticated ? getAccessToken() : null;
    response = await fetch(url, {
      ...init,
      headers: {
        Accept: "application/json",
        ...(init.headers ?? {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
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
    if (response.status === 401 && authenticated) {
      clearAccessToken();
      window.dispatchEvent(new Event("railmind:unauthorized"));
    }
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

export function searchCatalogTrains(
  query: string,
  offset = 0,
  limit = 60,
  signal?: AbortSignal,
): Promise<CatalogTrainPageResponse> {
  const params = new URLSearchParams({ q: query, offset: String(offset), limit: String(limit) });
  return fetchJson<CatalogTrainPageResponse>(`/api/v1/catalog/trains?${params.toString()}`, signal);
}

export function fetchCatalogTrainDetails(
  trainCode: string,
  signal?: AbortSignal,
): Promise<TrainServiceResponse> {
  return fetchJson<TrainServiceResponse>(
    `/api/v1/catalog/trains/${encodeURIComponent(trainCode)}`,
    signal,
  );
}

export function fetchCatalogStationDetails(
  stationCode: string,
  signal?: AbortSignal,
  serviceOffset = 0,
  serviceLimit = 12,
): Promise<StationCatalogDetailResponse> {
  const params = new URLSearchParams({ service_offset: String(serviceOffset), service_limit: String(serviceLimit) });
  return fetchJson<StationCatalogDetailResponse>(
    `/api/v1/catalog/stations/${encodeURIComponent(stationCode)}?${params.toString()}`,
    signal,
  );
}

export function fetchSimulationDemo(signal?: AbortSignal): Promise<SimulationResponse> {
  return fetchJson<SimulationResponse>("/api/v1/simulation/demo", signal);
}

export function fetchDisruptionsDemo(signal?: AbortSignal): Promise<DisruptionDemoResponse> {
  return fetchJson<DisruptionDemoResponse>("/api/v1/disruptions/demo", signal);
}

export function runCustomDisruption(request: DisruptionRunRequest): Promise<DisruptionScenarioResponse> {
  return fetchJson<DisruptionScenarioResponse>(
    "/api/v1/disruptions/run",
    undefined,
    { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(request) },
  );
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

export async function signup(request: SignupRequest): Promise<UserResponse> {
  return fetchJson<UserResponse>(
    "/api/v1/auth/signup",
    undefined,
    { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(request) },
    false,
  );
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const response = await fetchJson<LoginResponse>(
    "/api/v1/auth/login",
    undefined,
    { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) },
    false,
  );
  setAccessToken(response.access_token);
  return response;
}

export function fetchCurrentUser(signal?: AbortSignal): Promise<UserResponse> {
  return fetchJson<UserResponse>("/api/v1/auth/me", signal);
}

export function fetchUsers(signal?: AbortSignal): Promise<UserResponse[]> {
  return fetchJson<UserResponse[]>("/api/v1/admin/users", signal);
}

export async function downloadPublicTimetableCsv(): Promise<Blob> {
  const token = getAccessToken();
  let response: Response;
  try {
    response = await fetch("/api/v1/catalog/admin/exports/timetable.csv", {
      headers: { Accept: "text/csv", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    });
  } catch {
    throw new ApiRequestError("Could not reach the API to export the timetable.");
  }
  if (response.status === 401) {
    clearAccessToken();
    window.dispatchEvent(new Event("railmind:unauthorized"));
  }
  if (!response.ok) {
    throw new ApiRequestError(response.status === 403 ? "The full timetable export is restricted to admins." : `Timetable export failed (HTTP ${response.status}).`, response.status);
  }
  return response.blob();
}

export function updateUserRole(userId: number, role: UserRole): Promise<UserResponse> {
  return fetchJson<UserResponse>(
    `/api/v1/admin/users/${userId}/role`,
    undefined,
    { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ role }) },
  );
}
