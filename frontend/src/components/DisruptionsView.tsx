import { useState } from "react";

import type { DisruptionDemoResponse, ImpactType } from "../types/api";
import { formatLabel, formatMinuteOfDay, formatSignedMinutes } from "../utils/format";

interface DisruptionsViewProps {
  disruptions: DisruptionDemoResponse;
}

function impactBadgeClass(impactType: ImpactType): string {
  switch (impactType) {
    case "cancelled":
      return "badge badge-danger";
    case "propagated_delay":
    case "combined_delay":
    case "direct_delay":
      return "badge badge-warn";
    case "rerouted":
      return "badge badge-info";
    default:
      return "badge badge-ok";
  }
}

export function DisruptionsView({ disruptions }: DisruptionsViewProps) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const scenarios = disruptions.scenarios;
  const activeScenario = scenarios[selectedIndex] ?? scenarios[0];

  if (!activeScenario) {
    return (
      <div className="state-box" role="status">
        No disruption scenarios returned by the API.
      </div>
    );
  }

  const delayEntries = Object.entries(activeScenario.departure_delays_minutes);

  return (
    <div className="view-stack">
      <section className="card">
        <div className="card-header">
          <div>
            <h2>Disruption Scenario Comparisons</h2>
            <p className="card-subtitle">
              Capacity-aware baseline vs disrupted runs from{" "}
              <code>GET /api/v1/disruptions/demo</code>.
            </p>
          </div>
          <span className="badge badge-synthetic">Synthetic Scenarios</span>
        </div>

        <div className="pill-tabs" role="tablist" aria-label="Disruption scenarios">
          {scenarios.map((scenario, idx) => (
            <button
              key={scenario.name}
              type="button"
              role="tab"
              aria-selected={idx === selectedIndex}
              className={idx === selectedIndex ? "pill-tab active" : "pill-tab"}
              onClick={() => setSelectedIndex(idx)}
            >
              {scenario.name}
            </button>
          ))}
        </div>

        <div className="scenario-meta-strip">
          <div>
            <span className="meta-label">Injected Departure Delays:</span>{" "}
            {delayEntries.length > 0
              ? delayEntries.map(([code, mins]) => `${code}: +${mins} min`).join(", ")
              : "None"}
          </div>
          <div>
            <span className="meta-label">Blocked Segments:</span>{" "}
            {activeScenario.blocked_segment_codes.length > 0
              ? activeScenario.blocked_segment_codes.join(", ")
              : "None"}
          </div>
          <div>
            <span className="meta-label">Events (Baseline → Disrupted):</span>{" "}
            {activeScenario.baseline.events.length} → {activeScenario.disrupted.events.length}
          </div>
        </div>

        <div className="impact-grid">
          {activeScenario.impacts.map((impact) => (
            <article className="impact-card" key={impact.train_code}>
              <div className="impact-card-top">
                <div className="impact-title-row">
                  <code>{impact.train_code}</code>
                  <span className={impactBadgeClass(impact.impact_type)}>
                    {formatLabel(impact.impact_type)}
                  </span>
                </div>
                <span
                  className={
                    impact.status === "cancelled" ? "badge badge-danger" : "badge badge-ok"
                  }
                >
                  {impact.status}
                </span>
              </div>

              <p className="impact-explanation">{impact.explanation}</p>

              <dl className="detail-list">
                <div>
                  <dt>Direct Delay</dt>
                  <dd>{impact.direct_departure_delay_minutes} min</dd>
                </div>
                <div>
                  <dt>Baseline Arrival</dt>
                  <dd>{formatMinuteOfDay(impact.baseline_arrival_minute)}</dd>
                </div>
                <div>
                  <dt>Disrupted Arrival</dt>
                  <dd>
                    {impact.disrupted_arrival_minute != null
                      ? formatMinuteOfDay(impact.disrupted_arrival_minute)
                      : "Cancelled"}
                  </dd>
                </div>
                <div>
                  <dt>Arrival Change</dt>
                  <dd>
                    {impact.arrival_change_minutes != null
                      ? formatSignedMinutes(impact.arrival_change_minutes)
                      : "N/A"}
                  </dd>
                </div>
                <div className="detail-span">
                  <dt>Baseline Route</dt>
                  <dd>{impact.baseline_route_station_codes.join(" → ")}</dd>
                </div>
                <div className="detail-span">
                  <dt>Disrupted Route</dt>
                  <dd>
                    {impact.disrupted_route_station_codes
                      ? impact.disrupted_route_station_codes.join(" → ")
                      : "No runnable path"}
                  </dd>
                </div>
              </dl>
            </article>
          ))}
        </div>
      </section>

      <section className="card">
        <div className="card-header">
          <h3>Disrupted Run Event Trace ({activeScenario.disrupted.events.length} events)</h3>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Service</th>
                <th>Event</th>
                <th>Station / Segment</th>
                <th>Delay</th>
              </tr>
            </thead>
            <tbody>
              {activeScenario.disrupted.events.map((ev, index) => {
                const location = ev.segment_code
                  ? `${ev.segment_code} (${ev.from_station_code ?? "?"} → ${ev.to_station_code ?? "?"})`
                  : (ev.station_code ?? "—");
                return (
                  <tr key={`${ev.train_code}-${ev.time_minute}-${ev.event_type}-${index}`}>
                    <td>{formatMinuteOfDay(ev.time_minute)}</td>
                    <td>
                      <code>{ev.train_code}</code>
                    </td>
                    <td>
                      <span className="badge badge-neutral">{formatLabel(ev.event_type)}</span>
                    </td>
                    <td>{location}</td>
                    <td>{ev.delay_minutes != null ? `${ev.delay_minutes} min` : "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
