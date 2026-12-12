import { useState } from "react";

import type { NetworkResponse, SimulationResponse } from "../types/api";
import { formatLabel, formatScheduleMinute, formatRoute, formatRouteSummary, formatSignedMinutes, formatTrain } from "../utils/format";

interface SimulationViewProps {
  simulation: SimulationResponse;
  network: NetworkResponse;
}

export function SimulationView({ simulation, network }: SimulationViewProps) {
  const [trainFilter, setTrainFilter] = useState<string>("ALL");

  const trainCodes = Array.from(new Set(simulation.services.map((s) => s.train_code)));
  const visibleEvents =
    trainFilter === "ALL"
      ? simulation.events
      : simulation.events.filter((ev) => ev.train_code === trainFilter);

  return (
    <div className="view-stack">
      <section className="card">
        <div className="card-header">
          <div>
            <h2>Deterministic Baseline Simulation</h2>
            <p className="card-subtitle">
              Discrete-event movement summary from <code>GET /api/v1/simulation/demo</code>.
            </p>
          </div>
          <span className="badge badge-synthetic">Educational Simulation</span>
        </div>
        <p className="viewer-note">
          Scheduled columns use a static public timetable snapshot. “Simulated” columns are model output and do not show live train positions or running status.
        </p>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Service</th>
                <th>Route</th>
                <th>Sched. Arr</th>
                <th>Sim. Arr</th>
                <th>Running</th>
                <th>Deviation</th>
              </tr>
            </thead>
            <tbody>
              {simulation.services.map((run) => (
                <tr key={run.train_code}>
                  <td>
                    <span className="train-label"><code>{run.train_code}</code><small>{network.train_services.find((service) => service.code === run.train_code)?.name ?? run.train_code}</small></span>
                  </td>
                  <td>
                    <span>{formatRouteSummary(run.route_station_codes, network.stations)}</span>
                    <details className="route-details"><summary>{run.route_station_codes.length} stops · full route</summary><p>{formatRoute(run.route_station_codes, network.stations)}</p></details>
                  </td>
                  <td>{formatScheduleMinute(run.scheduled_arrival_minute)}</td>
                  <td>{formatScheduleMinute(run.simulated_arrival_minute)}</td>
                  <td>{run.running_minutes.toFixed(2)} min</td>
                  <td>
                    <span
                      className={
                        run.schedule_deviation_minutes > 5
                          ? "badge badge-danger"
                          : run.schedule_deviation_minutes < -5
                            ? "badge badge-info"
                            : "badge badge-ok"
                      }
                    >
                      {formatSignedMinutes(run.schedule_deviation_minutes)}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="card">
        <div className="card-header">
          <div>
            <h3>Simulation Event Timeline ({visibleEvents.length})</h3>
            <p className="card-subtitle">Ordered discrete events emitted by SimPy.</p>
          </div>
          <div className="filter-group">
            <label htmlFor="sim-train-filter">Filter service:</label>
            <select
              id="sim-train-filter"
              value={trainFilter}
              onChange={(e) => setTrainFilter(e.target.value)}
            >
              <option value="ALL">All services ({simulation.events.length})</option>
              {trainCodes.map((code) => (
                <option key={code} value={code}>
                  {formatTrain(code, network.train_services)}
                </option>
              ))}
            </select>
          </div>
        </div>

        <details className="trace-details">
          <summary>Open event-by-event timeline ({visibleEvents.length})</summary>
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
              {visibleEvents.map((ev, index) => {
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

      <section className="card card-muted">
        <h3>Modeling Assumptions</h3>
        <ul className="plain-list">
          {simulation.assumptions.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
