import { useState } from "react";

import type { AnalyticsDemoResponse } from "../types/api";

interface SustainabilityViewProps {
  analytics: AnalyticsDemoResponse;
}

type ServiceGroup = "passenger" | "goods";
type Traction = "electricity" | "diesel";

const benchmarks = {
  passenger: {
    label: "Passenger and proportion of mixed services",
    electricity: { previous: 18.8, latest: 18.7 },
    diesel: { previous: 3.42, latest: 1.88 },
  },
  goods: {
    label: "Goods and proportion of mixed services",
    electricity: { previous: 6.22, latest: 6.5 },
    diesel: { previous: 1.98, latest: 1.46 },
  },
} as const;

const numberFormat = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 });

function BenchmarkBars({ traction }: { traction: Traction }) {
  const unit = traction === "electricity" ? "kWh" : "litres";
  const maxValue = Math.max(...Object.values(benchmarks).flatMap((entry) => [
    entry[traction].previous,
    entry[traction].latest,
  ]));

  return (
    <div className="energy-benchmark-list" role="img" aria-label={`${unit} per 1,000 gross tonne-kilometres, compared across financial years`}>
      {Object.entries(benchmarks).map(([key, entry]) => (
        <div className="energy-benchmark-row" key={key}>
          <div className="energy-benchmark-heading"><strong>{entry.label}</strong></div>
          <div className="energy-benchmark-year">
            <span>2023–24</span><strong>{numberFormat.format(entry[traction].previous)} {unit}</strong>
          </div>
          <div className="energy-benchmark-track"><span className="energy-benchmark-fill prior" style={{ width: `${(entry[traction].previous / maxValue) * 100}%` }} /></div>
          <div className="energy-benchmark-year">
            <span>2024–25</span><strong>{numberFormat.format(entry[traction].latest)} {unit}</strong>
          </div>
          <div className="energy-benchmark-track"><span className="energy-benchmark-fill latest" style={{ width: `${(entry[traction].latest / maxValue) * 100}%` }} /></div>
        </div>
      ))}
      <div className="energy-chart-legend"><span><i className="energy-legend-dot prior" />2023–24</span><span><i className="energy-legend-dot latest" />2024–25</span></div>
    </div>
  );
}

export function SustainabilityView({ analytics }: SustainabilityViewProps) {
  const [group, setGroup] = useState<ServiceGroup>("passenger");
  const [traction, setTraction] = useState<Traction>("electricity");
  const [massTonnes, setMassTonnes] = useState("600");
  const [distanceKm, setDistanceKm] = useState("100");

  const mass = Math.max(0, Number(massTonnes) || 0);
  const distance = Math.max(0, Number(distanceKm) || 0);
  const gtkm = mass * distance;
  const intensity = benchmarks[group][traction].latest;
  const estimate = (gtkm / 1000) * intensity;
  const unit = traction === "electricity" ? "kWh" : "litres of diesel";
  const scenarios = analytics.disruption_scenarios;
  const maxDeviation = Math.max(1, ...scenarios.flatMap((scenario) => [
    scenario.baseline.average_absolute_schedule_deviation_minutes,
    scenario.disrupted.average_absolute_schedule_deviation_minutes,
  ]));

  return (
    <div className="view-stack sustainability-view">
      <section className="sustainability-intro card">
        <div>
          <span className="badge badge-public">Annual public benchmarks</span>
          <h2>Green Rail &amp; Resilience Lab</h2>
          <p>Explore reported Indian Railways energy and electrification figures alongside the project’s separate, bounded disruption simulations.</p>
        </div>
        <div className="sustainability-vintage"><span>Latest benchmark year</span><strong>2024–25</strong><small>Snapshot through March 2025</small></div>
      </section>

      <div className="kpi-grid sustainability-kpis">
        <article className="kpi-card"><span className="kpi-label">Broad-gauge route electrified</span><strong className="kpi-value">97.24%</strong><span className="kpi-sub">65,510 route-km, excluding Konkan Railway</span></article>
        <article className="kpi-card"><span className="kpi-label">Solar capacity commissioned</span><strong className="kpi-value">571 MW</strong><span className="kpi-sub">220 MW rooftop + 351 MW land-based</span></article>
        <article className="kpi-card"><span className="kpi-label">Wind capacity commissioned</span><strong className="kpi-value">103.4 MW</strong><span className="kpi-sub">Railway systemwide figure</span></article>
        <article className="kpi-card"><span className="kpi-label">Energy benchmark period</span><strong className="kpi-value">FY 2024–25</strong><span className="kpi-sub">Compared with FY 2023–24 values</span></article>
      </div>

      <section className="two-col-grid sustainability-chart-grid">
        <article className="card chart-card">
          <div className="card-header"><div><h3>Electric traction energy intensity</h3><p className="card-subtitle">kWh per 1,000 gross tonne-kilometres (GTKMs)</p></div><span className="badge badge-public">Reported</span></div>
          <BenchmarkBars traction="electricity" />
          <p className="muted-note">The passenger figure decreased slightly while the goods figure rose; these are annual system indicators, not an individual train’s measured usage.</p>
        </article>
        <article className="card chart-card">
          <div className="card-header"><div><h3>Diesel traction energy intensity</h3><p className="card-subtitle">Litres per 1,000 gross tonne-kilometres (GTKMs)</p></div><span className="badge badge-public">Reported</span></div>
          <BenchmarkBars traction="diesel" />
          <p className="muted-note">The report’s passenger-and-mixed and goods-and-mixed categories are retained as published. This is not a train-specific emissions measurement.</p>
        </article>
      </section>

      <section className="card energy-calculator">
        <div className="card-header"><div><h3>Illustrative energy calculator</h3><p className="card-subtitle">Apply the FY 2024–25 system-average intensity to an example movement you define.</p></div><span className="badge badge-synthetic">Estimate</span></div>
        <div className="energy-calculator-grid">
          <div className="energy-inputs">
            <label>Service benchmark
              <select value={group} onChange={(event) => setGroup(event.target.value as ServiceGroup)}>
                <option value="passenger">Passenger and mixed services</option>
                <option value="goods">Goods and mixed services</option>
              </select>
            </label>
            <label>Traction energy type
              <select value={traction} onChange={(event) => setTraction(event.target.value as Traction)}>
                <option value="electricity">Electricity</option>
                <option value="diesel">Diesel</option>
              </select>
            </label>
            <label>Train gross mass (tonnes)
              <input type="number" min="1" max="100000" value={massTonnes} onChange={(event) => setMassTonnes(event.target.value)} inputMode="decimal" />
            </label>
            <label>Movement distance (km)
              <input type="number" min="1" max="100000" value={distanceKm} onChange={(event) => setDistanceKm(event.target.value)} inputMode="decimal" />
            </label>
          </div>
          <div className="energy-result" aria-live="polite">
            <span>Illustrative energy equivalent</span>
            <strong>{numberFormat.format(estimate)} <small>{unit}</small></strong>
            <p>{numberFormat.format(mass)} tonnes × {numberFormat.format(distance)} km = {numberFormat.format(gtkm)} GTKMs</p>
            <code>{numberFormat.format(gtkm)} ÷ 1,000 × {numberFormat.format(intensity)} {traction === "electricity" ? "kWh" : "L"}</code>
          </div>
        </div>
        <p className="caution-note"><strong>How to read this:</strong> This is a classroom-style estimate based on a systemwide annual average. It is not telemetry, a train-specific measurement, or a carbon-emissions calculation. The service group and traction type are assumptions for the example.</p>
      </section>

      <section className="card">
        <div className="card-header"><div><h3>Modeled disruption resilience</h3><p className="card-subtitle">Schedule deviation in the project’s seeded what-if runs; no real railway capacity or recovery data is used.</p></div><span className="badge badge-synthetic">Simulation only</span></div>
        {scenarios.length ? <div className="resilience-grid">{scenarios.map((scenario) => {
          const before = scenario.baseline.average_absolute_schedule_deviation_minutes;
          const after = scenario.disrupted.average_absolute_schedule_deviation_minutes;
          return <article className="resilience-scenario" key={scenario.name}>
            <h4>{scenario.name}</h4>
            <div className="resilience-statline"><span>Avg. absolute schedule deviation</span><strong>{before.toFixed(1)} → {after.toFixed(1)} min</strong></div>
            <div className="resilience-track"><span className="resilience-bar baseline" style={{ width: `${(before / maxDeviation) * 100}%` }} /></div>
            <div className="resilience-track"><span className="resilience-bar disrupted" style={{ width: `${(after / maxDeviation) * 100}%` }} /></div>
            <div className="resilience-foot"><span>{scenario.completed_service_count} completed</span><span>{scenario.cancelled_service_count} cancelled</span></div>
          </article>;
        })}</div> : <p className="muted-note">No scenario results are available.</p>}
        <div className="chart-legend-inline"><span><i className="legend-swatch ontime" />Baseline</span><span><i className="legend-swatch late" />Disrupted</span></div>
        <p className="muted-note">These scenarios use illustrative timetable-derived links and a small selected service subset. They are not an operational resilience score, safety assessment, or prediction.</p>
      </section>

      <section className="card sustainability-source">
        <div><h3>Source and method</h3><p>Energy intensity, route electrification, and commissioned renewable capacity are transcribed from the <strong>Indian Railways Annual Report &amp; Accounts 2024–25</strong>, with FY 2023–24 figures shown as published in the same report.</p><p><code>GTKMs = gross train mass (tonnes) × distance (km)</code><br /><code>Energy estimate = GTKMs ÷ 1,000 × reported intensity</code></p></div>
        <a className="btn-secondary" href="https://rb.indianrailways.gov.in/public/cms/pdf/reports/Indian_Railways_Annual_Statistical_Statements%2C_2024-25_%28Bilingual%29/Indian_Railways_Annual_Report_%26_Accounts%2C_2024-25_%28English%29/2026/06/1782386716259INDIAN_RAILWAYS_ANNUAL_REPORT__ACCOUNTS%2C_2024-25_%28ENGLISH%29_%281%29.pdf" target="_blank" rel="noreferrer">Open official annual report ↗</a>
      </section>
    </div>
  );
}
