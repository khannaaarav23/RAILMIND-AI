import { useCallback, useEffect, useState } from "react";

import {
  fetchAnalyticsDemo,
  fetchDisruptionsDemo,
  fetchInspectionDemo,
  fetchNetwork,
  fetchSimulationDemo,
} from "./api/client";
import { AnalyticsView } from "./components/AnalyticsView";
import { CopilotView } from "./components/CopilotView";
import { CorridorView } from "./components/CorridorView";
import { DisruptionsView } from "./components/DisruptionsView";
import { InspectionView } from "./components/InspectionView";
import { SimulationView } from "./components/SimulationView";
import { StatePanel } from "./components/StatePanel";
import type {
  AnalyticsDemoResponse,
  DisruptionDemoResponse,
  InspectionDemoResponse,
  NetworkResponse,
  SimulationResponse,
} from "./types/api";

type TabId =
  | "corridor"
  | "simulation"
  | "disruptions"
  | "inspection"
  | "analytics"
  | "copilot";

interface ResourceState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
}

const TABS: { id: TabId; label: string }[] = [
  { id: "corridor", label: "Corridor & Network" },
  { id: "simulation", label: "Simulation" },
  { id: "disruptions", label: "Disruptions" },
  { id: "inspection", label: "Synthetic Inspection" },
  { id: "analytics", label: "Analytics" },
  { id: "copilot", label: "Copilot" },
];

function initialResource<T>(): ResourceState<T> {
  return { data: null, loading: true, error: null };
}

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>("corridor");
  const [network, setNetwork] = useState<ResourceState<NetworkResponse>>(initialResource);
  const [simulation, setSimulation] = useState<ResourceState<SimulationResponse>>(initialResource);
  const [disruptions, setDisruptions] =
    useState<ResourceState<DisruptionDemoResponse>>(initialResource);
  const [inspection, setInspection] =
    useState<ResourceState<InspectionDemoResponse>>(initialResource);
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
      void loadResource(fetchInspectionDemo, setInspection, signal);
      void loadResource(fetchAnalyticsDemo, setAnalytics, signal);
    },
    [loadResource],
  );

  useEffect(() => {
    const controller = new AbortController();
    loadAll(controller.signal);
    return () => controller.abort();
  }, [loadAll]);

  const anyLoading =
    network.loading ||
    simulation.loading ||
    disruptions.loading ||
    inspection.loading ||
    analytics.loading;

  return (
    <div className="app-shell">
      <div className="safety-banner" role="note">
        <strong>SYNTHETIC DATA • EDUCATIONAL SIMULATION ONLY</strong> — Fictional corridor and
        demonstration outputs. Not connected to live railway systems and not for operational,
        dispatch, or maintenance decisions.
      </div>

      <header className="top-header">
        <div className="header-inner">
          <div>
            <h1>RAILMIND AI</h1>
            <p className="header-subtitle">
              Read-only digital twin, disruption propagation, synthetic track inspection, analytics,
              and bounded copilot dashboard
            </p>
          </div>
          <div className="header-actions">
            <span className="badge badge-synthetic">Data Scope: Synthetic</span>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => loadAll()}
              disabled={anyLoading}
            >
              {anyLoading ? "Refreshing..." : "Refresh All"}
            </button>
          </div>
        </div>

        <nav className="tab-nav" aria-label="Dashboard sections">
          {TABS.map((tab) => (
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

      <main className="main-content">
        {activeTab === "corridor" ? (
          <StatePanel
            loading={network.loading}
            error={network.error}
            onRetry={() => void loadResource(fetchNetwork, setNetwork)}
            loadingLabel="Loading synthetic corridor and timetable..."
          >
            {network.data ? <CorridorView network={network.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "simulation" ? (
          <StatePanel
            loading={simulation.loading}
            error={simulation.error}
            onRetry={() => void loadResource(fetchSimulationDemo, setSimulation)}
            loadingLabel="Loading baseline simulation..."
          >
            {simulation.data ? <SimulationView simulation={simulation.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "disruptions" ? (
          <StatePanel
            loading={disruptions.loading}
            error={disruptions.error}
            onRetry={() => void loadResource(fetchDisruptionsDemo, setDisruptions)}
            loadingLabel="Loading disruption scenarios..."
          >
            {disruptions.data ? <DisruptionsView disruptions={disruptions.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "inspection" ? (
          <StatePanel
            loading={inspection.loading}
            error={inspection.error}
            onRetry={() => void loadResource(fetchInspectionDemo, setInspection)}
            loadingLabel="Loading synthetic inspection metadata..."
          >
            {inspection.data ? <InspectionView inspection={inspection.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "analytics" ? (
          <StatePanel
            loading={analytics.loading}
            error={analytics.error}
            onRetry={() => void loadResource(fetchAnalyticsDemo, setAnalytics)}
            loadingLabel="Loading analytics metrics..."
          >
            {analytics.data ? <AnalyticsView analytics={analytics.data} /> : null}
          </StatePanel>
        ) : null}

        {activeTab === "copilot" ? <CopilotView /> : null}
      </main>

      <footer className="app-footer">
        <span>
          RAILMIND AI Portfolio Showcase • Read-only UI consuming FastAPI via Vite <code>/api</code>{" "}
          proxy
        </span>
        <span>All records, runs, and findings are synthetic and educational.</span>
      </footer>
    </div>
  );
}
export default App;
