import { useCallback, useEffect, useState } from "react";

import {
  fetchAnalyticsDemo,
  fetchDisruptionsDemo,
  fetchNetwork,
  fetchSimulationDemo,
  clearAccessToken,
  fetchCurrentUser,
  getAccessToken,
} from "./api/client";
import { AdminUsersView } from "./components/AdminUsersView";
import { AuthView } from "./components/AuthView";
import { AnalyticsView } from "./components/AnalyticsView";
import { CopilotView } from "./components/CopilotView";
import { CorridorView } from "./components/CorridorView";
import { DisruptionsView } from "./components/DisruptionsView";
import { InspectionView } from "./components/InspectionView";
import { SimulationView } from "./components/SimulationView";
import { RailwayZonesView } from "./components/RailwayZonesView";
import { SustainabilityView } from "./components/SustainabilityView";
import { StatePanel } from "./components/StatePanel";
import type {
  AnalyticsDemoResponse,
  DisruptionDemoResponse,
  NetworkResponse,
  SimulationResponse,
  UserResponse,
} from "./types/api";

type TabId =
  | "corridor"
  | "zones"
  | "simulation"
  | "disruptions"
  | "inspection"
  | "analytics"
  | "sustainability"
  | "copilot"
  | "people";

type Theme = "light" | "dark";

interface ResourceState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

const TABS: { id: Exclude<TabId, "people">; label: string }[] = [
  { id: "corridor", label: "Corridor & Network" },
  { id: "zones", label: "Railway Zones" },
  { id: "simulation", label: "Simulation" },
  { id: "disruptions", label: "Disruptions" },
  { id: "inspection", label: "Track Inspection" },
  { id: "analytics", label: "Analytics" },
  { id: "sustainability", label: "Sustainability & Resilience" },
  { id: "copilot", label: "Copilot" },
];

function initialResource<T>(): ResourceState<T> {
  return { data: null, loading: true, error: null };
}

export function App() {
  const [theme, setTheme] = useState<Theme>(() => {
    try {
      return window.localStorage.getItem("railmind.theme") === "dark" ? "dark" : "light";
    } catch {
      return "light";
    }
  });
  const [activeTab, setActiveTab] = useState<TabId>("corridor");
  const [currentUser, setCurrentUser] = useState<UserResponse | null>(null);
  const [authChecking, setAuthChecking] = useState(true);
  const [network, setNetwork] = useState<ResourceState<NetworkResponse>>(initialResource);
  const [simulation, setSimulation] = useState<ResourceState<SimulationResponse>>(initialResource);
  const [disruptions, setDisruptions] =
    useState<ResourceState<DisruptionDemoResponse>>(initialResource);
  const [analytics, setAnalytics] =
    useState<ResourceState<AnalyticsDemoResponse>>(initialResource);

  const loadResource = useCallback(
    async <T,>(
      fetcher: (signal?: AbortSignal) => Promise<T>,
      setter: (next: ResourceState<T>) => void,
      signal?: AbortSignal,
    ) => {
      setter({ data: null, loading: true, error: null });
      try {
        const data = await fetcher(signal);
        if (!signal?.aborted) {
          setter({ data, loading: false, error: null });
        }
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") {
          return;
        }
        if (!signal?.aborted) {
          setter({
            data: null,
            loading: false,
            error: err instanceof Error ? err.message : "Unexpected API error.",
          });
        }
      }
    },
    [],
  );

  const loadAll = useCallback(
    (signal?: AbortSignal) => {
      void loadResource(fetchNetwork, setNetwork, signal);
      void loadResource(fetchSimulationDemo, setSimulation, signal);
      void loadResource(fetchDisruptionsDemo, setDisruptions, signal);
      void loadResource(fetchAnalyticsDemo, setAnalytics, signal);
    },
    [loadResource],
  );

  useEffect(() => {
    try { window.localStorage.setItem("railmind.theme", theme); } catch { /* Theme remains available for this session. */ }
  }, [theme]);

  useEffect(() => {
    if (!getAccessToken()) {
      setAuthChecking(false);
      return;
    }
    const controller = new AbortController();
    void fetchCurrentUser(controller.signal)
      .then(setCurrentUser)
      .catch(() => { clearAccessToken(); setCurrentUser(null); })
      .finally(() => setAuthChecking(false));
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const onUnauthorized = () => setCurrentUser(null);
    window.addEventListener("railmind:unauthorized", onUnauthorized);
    return () => window.removeEventListener("railmind:unauthorized", onUnauthorized);
  }, []);

  useEffect(() => {
    if (!currentUser) return;
    const controller = new AbortController();
    loadAll(controller.signal);
    return () => controller.abort();
  }, [currentUser, loadAll]);

  if (authChecking) {
    return <div className="theme-root" data-theme={theme}><main className="auth-loading"><span className="spinner" /> Checking your account…</main></div>;
  }
  if (!currentUser) {
    return <div className="theme-root" data-theme={theme}><AuthView theme={theme} onToggleTheme={() => setTheme(theme === "dark" ? "light" : "dark")} onSignedIn={(user) => { setCurrentUser(user); setActiveTab("corridor"); }} /></div>;
  }

  const visibleTabs = currentUser.role === "admin"
    ? [...TABS, { id: "people" as const, label: "Admin Console" }]
    : TABS;

  const anyLoading =
    network.loading ||
    simulation.loading ||
    disruptions.loading ||
    analytics.loading;

  return (
    <div className="app-shell" data-theme={theme}>
      <div className="safety-banner" role="note">
        <strong>PUBLIC TIMETABLE SNAPSHOT • SIMULATED OUTCOMES ONLY</strong> — Published schedule
        facts are static references; modeled events are not live status. No connection to railway
        operations, dispatch, or maintenance systems.
      </div>

      <header className="top-header">
        <div className="header-inner">
          <div>
            <h1>RAILMIND AI</h1>
            <p className="header-subtitle">
              Nationwide public timetable catalogue, simulation lab, analytics, and bounded copilot
            </p>
          </div>
          <div className="header-actions">
            <span className="user-chip"><span className="user-avatar">{currentUser.display_name.slice(0, 1).toUpperCase()}</span><span>{currentUser.display_name}<small>{currentUser.role}</small></span></span>
            <button type="button" className="btn-secondary theme-toggle" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`} aria-pressed={theme === "dark"}>
              <span aria-hidden="true">{theme === "dark" ? "☀" : "◐"}</span>{theme === "dark" ? "Light mode" : "Dark mode"}
            </button>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => loadAll()}
              disabled={anyLoading}
            >
              {anyLoading ? "Refreshing..." : "Refresh All"}
            </button>
            <button type="button" className="btn-secondary" onClick={() => { clearAccessToken(); setCurrentUser(null); }}>
              Sign out
            </button>
          </div>
        </div>

        <nav className="tab-nav" aria-label="Dashboard sections">
          {visibleTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={activeTab === tab.id ? "tab-button active" : "tab-button"}
              aria-current={activeTab === tab.id ? "page" : undefined}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </header>

      {activeTab === "corridor" ? (
        <section className="hero-banner">
          <img src="/images/railway-sunrise.png" alt="An unbranded passenger train crossing green countryside at sunrise" />
          <div className="hero-shade" />
          <div className="hero-copy">
            <span className="hero-kicker">A PERSONAL RAILWAY SANDBOX</span>
            <h2>India’s rail network.<br />Explore it your way.</h2>
            <p>Search public station records and train schedules, open route details, and explore a separate, clearly bounded simulation lab.</p>
            <div className="hero-meta"><span>{network.data ? `${network.data.catalog.station_count.toLocaleString()} stations` : "Public station network"}</span><span>{network.data ? `${network.data.catalog.train_schedule_count.toLocaleString()} train schedules` : "Dated static schedules"}</span><span>Public snapshot · no live status</span></div>
          </div>
        </section>
      ) : null}

      <main className="main-content">
        {activeTab === "corridor" ? (
          <StatePanel
            loading={network.loading}
            error={network.error}
            onRetry={() => void loadResource(fetchNetwork, setNetwork)}
            loadingLabel="Loading public route and timetable snapshot..."
          >
            {network.data ? <CorridorView network={network.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "zones" ? (
          <StatePanel
            loading={network.loading}
            error={network.error}
            onRetry={() => void loadResource(fetchNetwork, setNetwork)}
            loadingLabel="Loading railway-zone snapshot…"
          >
            {network.data ? <RailwayZonesView stations={network.data.stations} source={network.data.catalog.dataset_source} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "simulation" ? (
          <StatePanel
            loading={simulation.loading || network.loading}
            error={simulation.error ?? network.error}
            onRetry={() => {
              void loadResource(fetchSimulationDemo, setSimulation);
              if (network.error) void loadResource(fetchNetwork, setNetwork);
            }}
            loadingLabel="Loading baseline simulation..."
          >
            {simulation.data && network.data ? <SimulationView simulation={simulation.data} network={network.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "disruptions" ? (
          <StatePanel
            loading={disruptions.loading || network.loading}
            error={disruptions.error ?? network.error}
            onRetry={() => {
              void loadResource(fetchDisruptionsDemo, setDisruptions);
              if (network.error) void loadResource(fetchNetwork, setNetwork);
            }}
            loadingLabel="Loading disruption scenarios..."
          >
            {disruptions.data && network.data ? (
              <DisruptionsView
                disruptions={disruptions.data}
                canRunCustomScenario={currentUser.role === "admin"}
                network={network.data}
              />
            ) : null}
          </StatePanel>
        ) : null}

        {activeTab === "inspection" ? <InspectionView /> : null}

        {activeTab === "analytics" ? (
          <StatePanel
            loading={analytics.loading || network.loading}
            error={analytics.error ?? network.error}
            onRetry={() => {
              void loadResource(fetchAnalyticsDemo, setAnalytics);
              if (network.error) void loadResource(fetchNetwork, setNetwork);
            }}
            loadingLabel="Loading analytics metrics..."
          >
            {analytics.data && network.data ? <AnalyticsView analytics={analytics.data} network={network.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "sustainability" ? (
          <StatePanel
            loading={analytics.loading}
            error={analytics.error}
            onRetry={() => void loadResource(fetchAnalyticsDemo, setAnalytics)}
            loadingLabel="Loading sustainability and resilience indicators…"
          >
            {analytics.data ? <SustainabilityView analytics={analytics.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "copilot" ? <CopilotView /> : null}
        {activeTab === "people" && currentUser.role === "admin" ? <AdminUsersView network={network.data ?? undefined} /> : null}
      </main>

    </div>
  );
}
export default App;
