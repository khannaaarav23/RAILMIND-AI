import type { AnalyticsDemoResponse } from "../types/api";
import { formatLabel, formatSignedMinutes } from "../utils/format";

interface AnalyticsViewProps {
  analytics: AnalyticsDemoResponse;
}

export function AnalyticsView({ analytics }: AnalyticsViewProps) {
  const { baseline, disruption_scenarios: scenarios } = analytics;
  const maxEventCount = Math.max(1, ...baseline.event_counts.map((item) => item.count));

  return (
    <div className="view-stack">
      <div className="kpi-grid">
        <div className="kpi-card">
          <span className="kpi-label">Data Scope</span>
          <strong className="kpi-value">{analytics.data_scope.toUpperCase()}</strong>
          <span className="kpi-sub">Seeded corridor & fixed scenarios</span>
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
                      <code>{svc.train_code}</code>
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
