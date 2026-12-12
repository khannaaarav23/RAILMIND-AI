import { type FormEvent, useState } from "react";

import { runCustomDisruption } from "../api/client";
import type { DisruptionDemoResponse, ImpactType, NetworkResponse } from "../types/api";
import type { DisruptionScenarioResponse } from "../types/api";
import { formatLabel, formatScheduleMinute, formatRoute, formatRouteSummary, formatSignedMinutes, formatTrain } from "../utils/format";

interface DisruptionsViewProps {
  disruptions: DisruptionDemoResponse;
  canRunCustomScenario: boolean;
  network: NetworkResponse;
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

export function DisruptionsView({ disruptions, canRunCustomScenario, network }: DisruptionsViewProps) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [scenarioName, setScenarioName] = useState("My what-if scenario");
  const [trainCode, setTrainCode] = useState(network.train_services[0]?.code ?? "");
  const [delayMinutes, setDelayMinutes] = useState("20");
  const [blockedSegment, setBlockedSegment] = useState("");
  const [customResult, setCustomResult] = useState<DisruptionScenarioResponse | null>(null);
  const [customError, setCustomError] = useState<string | null>(null);
  const [customLoading, setCustomLoading] = useState(false);
  const scenarios = disruptions.scenarios;
  const activeScenario = scenarios[selectedIndex] ?? scenarios[0];
  const serviceNames = new Map(network.train_services.map((service) => [service.code, service.name]));

  if (!activeScenario) {
    return (
      <div className="state-box" role="status">
        No disruption scenarios returned by the API.
      </div>
    );
  }

  const delayEntries = Object.entries(activeScenario.departure_delays_minutes);

  async function submitCustomScenario(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setCustomLoading(true);
    setCustomError(null);
    try {
      const delay = Number(delayMinutes);
      const response = await runCustomDisruption({
        name: scenarioName,
        departure_delays_minutes: delay > 0 ? { [trainCode]: delay } : {},
        blocked_segment_codes: blockedSegment ? [blockedSegment] : [],
      });
      setCustomResult(response);
    } catch (cause) {
      setCustomError(cause instanceof Error ? cause.message : "Could not run this scenario.");
      setCustomResult(null);
    } finally {
      setCustomLoading(false);
    }
  }

  return (
    <div className="view-stack">
      <section className="card">
        <div className="card-header">
          <div>
            <h2>Disruption Scenario Comparisons</h2>
            <p className="card-subtitle">
              Public timetable baseline vs educational disruption scenarios from{" "}
              <code>GET /api/v1/disruptions/demo</code>.
            </p>
          </div>
          <span className="badge badge-synthetic">Modeled scenarios</span>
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
              ? delayEntries.map(([code, mins]) => code + " · " + (serviceNames.get(code) ?? formatTrain(code)) + ": +" + mins + " min").join(", ")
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
                  <span className="train-label"><code>{impact.train_code}</code><small>{serviceNames.get(impact.train_code) ?? formatTrain(impact.train_code).split(" · ")[1]}</small></span>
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
                  <dd>{formatScheduleMinute(impact.baseline_arrival_minute)}</dd>
                </div>
                <div>
                  <dt>Disrupted Arrival</dt>
                  <dd>
                    {impact.disrupted_arrival_minute != null
                      ? formatScheduleMinute(impact.disrupted_arrival_minute)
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
                <div className="detail-span route-summary-detail">
                  <dt>Route</dt>
                  <dd>{formatRouteSummary(impact.baseline_route_station_codes, network.stations)}</dd>
                  <details className="route-details">
                    <summary>Compare route details · {impact.baseline_route_station_codes.length} baseline stops</summary>
                    <div className="route-compare">
                      <p><strong>Baseline:</strong> {formatRoute(impact.baseline_route_station_codes, network.stations)}</p>
                      <p><strong>Disrupted:</strong> {impact.disrupted_route_station_codes
                        ? formatRoute(impact.disrupted_route_station_codes, network.stations)
                        : "No runnable path"}</p>
                    </div>
                  </details>
                </div>
              </dl>
            </article>
          ))}
        </div>
      </section>

      <section className="card custom-scenario-card">
        <div className="card-header">
          <div>
            <h3>Scenario workshop</h3>
            <p className="card-subtitle">Try a local what-if with a public scheduled train. The run is temporary and never changes timetable records.</p>
          </div>
          <span className="badge badge-role">Admin tool · simulation only</span>
        </div>
        {canRunCustomScenario ? (
          <>
            <form className="scenario-form" onSubmit={(event) => void submitCustomScenario(event)}>
              <label>Scenario name<input required minLength={3} maxLength={80} value={scenarioName} onChange={(event) => setScenarioName(event.target.value)} /></label>
              <label>Train<select value={trainCode} onChange={(event) => setTrainCode(event.target.value)}>{network.train_services.map((service) => <option key={service.code} value={service.code}>{service.code} · {service.name}</option>)}</select></label>
              <label>Departure delay (minutes)<input type="number" min={0} max={360} value={delayMinutes} onChange={(event) => setDelayMinutes(event.target.value)} /></label>
              <label>Optional blocked segment<select value={blockedSegment} onChange={(event) => setBlockedSegment(event.target.value)}><option value="">No blocked segment</option>{network.track_segments.map((segment) => <option key={segment.code} value={segment.code}>{segment.code} · {segment.from_station_code} ↔ {segment.to_station_code}</option>)}</select></label>
              <button className="btn-primary" type="submit" disabled={customLoading || (Number(delayMinutes) === 0 && !blockedSegment)}>{customLoading ? "Running model…" : "Run what-if"}</button>
            </form>
            {customError ? <div className="state-box state-error" role="alert">{customError}</div> : null}
            {customResult ? (
              <div className="custom-result" aria-live="polite">
                <h4>{customResult.name} <span className="badge badge-synthetic">Modeled outcome · not live</span></h4>
                <div className="table-wrap"><table><thead><tr><th>Train</th><th>Outcome</th><th>Scheduled reference</th><th>Modeled arrival change</th></tr></thead><tbody>
                  {customResult.impacts.map((impact) => <tr key={impact.train_code}><td><code>{impact.train_code}</code> · {serviceNames.get(impact.train_code) ?? impact.train_code}</td><td>{impact.status} · {formatLabel(impact.impact_type)}</td><td>{formatScheduleMinute(impact.baseline_arrival_minute)}</td><td>{impact.arrival_change_minutes == null ? "No route" : formatSignedMinutes(impact.arrival_change_minutes)}</td></tr>)}
                </tbody></table></div>
                <p className="muted-note">The baseline column is the model’s timetable comparison point. This does not report a live train position or operating status.</p>
              </div>
            ) : null}
          </>
        ) : (
          <div className="viewer-note"><strong>Viewer access</strong><p>Admins can run temporary simulated what-if scenarios. Viewers can explore public schedules and fixed examples; no account can change published timetables or control railway systems.</p></div>
        )}
      </section>

      <section className="card">
        <details className="trace-details">
        <summary className="trace-summary">Open disrupted event trace · {activeScenario.disrupted.events.length} events</summary>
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
                    <td>{formatScheduleMinute(ev.time_minute)}</td>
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
        </details>
      </section>
    </div>
  );
}
