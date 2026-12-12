import type { AnalyticsDemoResponse, NetworkResponse } from "../types/api";
import { formatLabel, formatSignedMinutes, formatTrain } from "../utils/format";

interface AnalyticsViewProps {
  analytics: AnalyticsDemoResponse;
  network: NetworkResponse;
}

export function AnalyticsView({ analytics, network }: AnalyticsViewProps) {
  const { baseline, disruption_scenarios: scenarios } = analytics;
  const maxEventCount = Math.max(1, ...baseline.event_counts.map((item) => item.count));
  const punctualityTotal = Math.max(1, baseline.service_count);
  const earlyPct = (baseline.early_service_count / punctualityTotal) * 100;
  const onTimePct = (baseline.on_time_service_count / punctualityTotal) * 100;
  const latePct = (baseline.late_service_count / punctualityTotal) * 100;
  const maxDeviation = Math.max(5, ...baseline.services.map((service) => Math.abs(service.schedule_deviation_minutes)));
  const typeCounts = new Map<string, number>();
  for (const service of network.train_services) {
    typeCounts.set(service.service_type, (typeCounts.get(service.service_type) ?? 0) + 1);
  }
  const typeMix = [...typeCounts.entries()].sort((a, b) => b[1] - a[1]);
  const mixColors = ["var(--chart-early)", "var(--chart-ontime)", "var(--chart-late)", "var(--accent)", "#5b7fa6", "#7c6aa6"];
  let mixCursor = 0;
  const mixGradient = "conic-gradient(" + typeMix.map(([, count], index) => {
    const start = mixCursor;
    mixCursor += (count / Math.max(1, network.train_services.length)) * 100;
    return mixColors[index % mixColors.length] + " " + start + "% " + mixCursor + "%";
  }).join(", ") + ")";
  const stopCounts = new Map<string, number>();
  for (const service of network.train_services) {
    for (const stop of service.stops) stopCounts.set(stop.station_code, (stopCounts.get(stop.station_code) ?? 0) + 1);
  }
  const busiestStations = [...stopCounts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10);
  const stationMax = Math.max(1, ...busiestStations.map(([, count]) => count));
  const stationNames = new Map(network.stations.map((station) => [station.code, station.name]));
  const departuresByHour = Array.from({ length: 24 }, () => 0);
  for (const service of network.train_services) departuresByHour[Math.floor((service.scheduled_departure_minute % 1440) / 60)] += 1;
  const departureMax = Math.max(1, ...departuresByHour);
  const maxScenarioDeviation = Math.max(1, ...scenarios.flatMap((scenario) => [
    scenario.baseline.average_absolute_schedule_deviation_minutes,
    scenario.disrupted.average_absolute_schedule_deviation_minutes,
  ]));

  return (
    <div className="view-stack">
      <div className="kpi-grid">
        <div className="kpi-card">
          <span className="kpi-label">Data Scope</span>
          <strong className="kpi-value">Public + modeled</strong>
          <span className="kpi-sub">Static timetable facts and simulation output</span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Baseline Services / Events</span>
          <strong className="kpi-value">
            {baseline.service_count} / {baseline.event_count}
          </strong>
          <span className="kpi-sub">Deterministic SimPy output</span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Avg Running Time</span>
          <strong className="kpi-value">{baseline.average_running_minutes.toFixed(2)} min</strong>
          <span className="kpi-sub">
            Avg abs deviation: {baseline.average_absolute_schedule_deviation_minutes.toFixed(2)} min
          </span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Punctuality (±{baseline.punctuality_tolerance_minutes} min)</span>
          <strong className="kpi-value">
            {baseline.early_service_count}E / {baseline.on_time_service_count}O /{" "}
            {baseline.late_service_count}L
          </strong>
          <span className="kpi-sub">Early / On-time / Late (demo tolerance)</span>
        </div>
      </div>

      <div className="analytics-visual-grid">
        <section className="card chart-card">
          <div className="card-header"><div><h3>Published service mix</h3><p className="card-subtitle">Schedule categories across the {network.train_services.length} simulation-selected services (out of {network.catalog.train_schedule_count.toLocaleString()} total).</p></div><span className="badge badge-public">Simulation subset</span></div>
          <div className="donut-layout">
            <div className="punctuality-donut service-mix-donut" style={{ background: mixGradient }} role="img" aria-label="Donut chart of public train service categories"><span><strong>{network.train_services.length}</strong><small>services</small></span></div>
            <ul className="chart-legend">{typeMix.map(([type, count], index) => <li key={type}><span className="legend-swatch" style={{ background: mixColors[index % mixColors.length] }} />{type}<strong>{count}</strong></li>)}</ul>
          </div>
          <p className="muted-note">Service labels are copied from the public snapshot and may differ in completeness by source.</p>
        </section>

        <section className="card chart-card">
          <div className="card-header"><div><h3>Most served stations</h3><p className="card-subtitle">Count of stored stops among the {network.train_services.length} simulation-selected services.</p></div><span className="badge badge-public">Simulation subset</span></div>
          <div className="bar-list station-activity-bars">{busiestStations.map(([code, count]) => <div className="bar-row" key={code}><div className="bar-label-row"><span><code>{code}</code> {stationNames.get(code) ?? code}</span><strong>{count}</strong></div><div className="bar-track"><div className="bar-fill" style={{ width: (count / stationMax) * 100 + "%" }} /></div></div>)}</div>
        </section>
      </div>

      <div className="two-col-grid">
        <section className="card chart-card">
          <div className="card-header"><div><h3>Scheduled departure profile</h3><p className="card-subtitle">The {network.train_services.length} simulation-selected services grouped by listed departure hour.</p></div><span className="badge badge-public">Not live</span></div>
          <div className="hour-chart" role="img" aria-label="Columns showing scheduled train departure counts by hour">{departuresByHour.map((count, hour) => <div className="hour-column" key={hour} title={String(hour).padStart(2, "0") + ":00 — " + count + " service(s)"}><span style={{ height: Math.max(3, (count / departureMax) * 100) + "%" }} /><small>{hour % 3 === 0 ? String(hour).padStart(2, "0") : ""}</small></div>)}</div>
          <div className="chart-axis-labels"><span>00:00</span><span>12:00</span><span>23:00</span></div>
        </section>
        <section className="card chart-card">
          <div className="card-header"><div><h3>Scenario deviation comparison</h3><p className="card-subtitle">Average absolute arrival deviation in each deterministic run.</p></div><span className="badge badge-synthetic">Model output</span></div>
          <div className="scenario-comparison">{scenarios.map((scenario) => <div className="scenario-compare-row" key={scenario.name}><div className="bar-label-row"><strong>{scenario.name}</strong><span>{scenario.baseline.average_absolute_schedule_deviation_minutes.toFixed(1)} → {scenario.disrupted.average_absolute_schedule_deviation_minutes.toFixed(1)} min</span></div><div className="compare-bars"><span className="compare-baseline" style={{ width: (scenario.baseline.average_absolute_schedule_deviation_minutes / maxScenarioDeviation) * 100 + "%" }} /><span className="compare-disrupted" style={{ width: (scenario.disrupted.average_absolute_schedule_deviation_minutes / maxScenarioDeviation) * 100 + "%" }} /></div></div>)}</div>
          <div className="chart-legend-inline"><span><i className="legend-swatch early" />Baseline</span><span><i className="legend-swatch late" />Disrupted</span></div>
        </section>
      </div>

      <div className="two-col-grid">
        <section className="card chart-card">
          <div className="card-header"><div><h3>Schedule deviation</h3><p className="card-subtitle">Simulated arrival compared with the published schedule. Early values extend left; late values extend right.</p></div><span className="badge badge-synthetic">Modeled</span></div>
          <div className="deviation-chart" role="img" aria-label="Bar chart showing simulated schedule deviation for each train">
            <div className="deviation-axis"><span>Early</span><span>On schedule</span><span>Late</span></div>
            {baseline.services.map((service) => {
              const width = Math.min(48, (Math.abs(service.schedule_deviation_minutes) / maxDeviation) * 48);
              return (
                <div className="deviation-row" key={service.train_code}>
                  <strong>{service.train_code}</strong>
                  <div className="deviation-track"><span className="deviation-zero" /><span className={service.schedule_deviation_minutes < 0 ? "deviation-fill early" : "deviation-fill late"} style={{ width: `${width}%` }} /></div>
                  <span className="deviation-value">{formatSignedMinutes(service.schedule_deviation_minutes)}</span>
                </div>
              );
            })}
          </div>
          <p className="muted-note">This compares model output against the timetable snapshot; it is not a report of current train running.</p>
        </section>

        <section className="card chart-card">
          <div className="card-header"><div><h3>Modeled punctuality mix</h3><p className="card-subtitle">Share of seeded train schedules within the project’s five-minute tolerance.</p></div><span className="badge badge-synthetic">Model output</span></div>
          <div className="donut-layout">
            <div className="punctuality-donut" style={{ background: `conic-gradient(var(--chart-early) 0 ${earlyPct}%, var(--chart-ontime) ${earlyPct}% ${earlyPct + onTimePct}%, var(--chart-late) ${earlyPct + onTimePct}% ${earlyPct + onTimePct + latePct}%)` }} role="img" aria-label={`${baseline.early_service_count} early, ${baseline.on_time_service_count} on-time, ${baseline.late_service_count} late in the simulation`}>
              <span><strong>{baseline.service_count}</strong><small>services</small></span>
            </div>
            <ul className="chart-legend">
              <li><span className="legend-swatch early" />Early <strong>{baseline.early_service_count}</strong></li>
              <li><span className="legend-swatch ontime" />Within tolerance <strong>{baseline.on_time_service_count}</strong></li>
              <li><span className="legend-swatch late" />Late <strong>{baseline.late_service_count}</strong></li>
            </ul>
          </div>
        </section>
      </div>

      <div className="two-col-grid">
        <section className="card">
          <div className="card-header">
            <h3>Baseline Service Metrics</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Service</th>
                  <th>Running Time</th>
                  <th>Schedule Deviation</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {baseline.services.map((svc) => (
                  <tr key={svc.train_code}>
                    <td>
                      <span className="train-label"><code>{svc.train_code}</code><small>{formatTrain(svc.train_code, network.train_services).split(" · ")[1] ?? svc.train_code}</small></span>
                    </td>
                    <td>{svc.running_minutes.toFixed(2)} min</td>
                    <td>{formatSignedMinutes(svc.schedule_deviation_minutes)}</td>
                    <td>
                      <span
                        className={
                          svc.punctuality_status === "late"
                            ? "badge badge-danger"
                            : svc.punctuality_status === "early"
                              ? "badge badge-info"
                              : "badge badge-ok"
                        }
                      >
                        {formatLabel(svc.punctuality_status)}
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
            <h3>Baseline Event Distribution</h3>
          </div>
          <div className="bar-list">
            {baseline.event_counts.map((item) => {
              const pct = Math.round((item.count / maxEventCount) * 100);
              return (
                <div className="bar-row" key={item.event_type}>
                  <div className="bar-label-row">
                    <span>{formatLabel(item.event_type)}</span>
                    <strong>{item.count}</strong>
                  </div>
                  <div className="bar-track">
                    <div className="bar-fill" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </div>

      <section className="card">
        <div className="card-header">
          <div>
            <h3>Disruption Scenario Aggregates</h3>
            <p className="card-subtitle">
              Reconciled KPIs from <code>GET /api/v1/analytics/demo</code>.
            </p>
          </div>
        </div>
        <div className="two-col-grid">
          {scenarios.map((scenario) => (
            <article className="scenario-analytics-card" key={scenario.name}>
              <h4>{scenario.name}</h4>
              <dl className="detail-list">
                <div>
                  <dt>Completed / Cancelled</dt>
                  <dd>
                    {scenario.completed_service_count} completed / {scenario.cancelled_service_count}{" "}
                    cancelled
                  </dd>
                </div>
                <div>
                  <dt>Avg Arrival Change</dt>
                  <dd>
                    {scenario.average_arrival_change_minutes != null
                      ? formatSignedMinutes(scenario.average_arrival_change_minutes)
                      : "N/A"}
                  </dd>
                </div>
                <div>
                  <dt>Disrupted Events</dt>
                  <dd>{scenario.disrupted.event_count}</dd>
                </div>
                <div>
                  <dt>Disrupted Avg Running</dt>
                  <dd>{scenario.disrupted.average_running_minutes.toFixed(2)} min</dd>
                </div>
              </dl>

              <div className="chip-row">
                {scenario.impact_counts.map((ic) => (
                  <span className="badge badge-neutral" key={ic.impact_type}>
                    {formatLabel(ic.impact_type)}: {ic.count}
                  </span>
                ))}
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="card card-muted">
        <h3>Analytics Limitations</h3>
        <ul className="plain-list">
          {analytics.limitations.map((limit) => (
            <li key={limit}>{limit}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
