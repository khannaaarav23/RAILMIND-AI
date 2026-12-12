import { useEffect, useMemo, useState } from "react";

import { fetchCatalogStationDetails, fetchCatalogTrainDetails } from "../api/client";
import type { StationCatalogDetailResponse, StationResponse, TrainServiceResponse } from "../types/api";
import { formatScheduleMinute } from "../utils/format";

interface ZoneInfo {
  code: string;
  name: string;
  aliases?: string[];
}

const ZONES: ZoneInfo[] = [
  { code: "CR", name: "Central Railway" },
  { code: "ER", name: "Eastern Railway" },
  { code: "ECR", name: "East Central Railway" },
  { code: "ECoR", name: "East Coast Railway", aliases: ["ECOR"] },
  { code: "NR", name: "Northern Railway" },
  { code: "NCR", name: "North Central Railway" },
  { code: "NER", name: "North Eastern Railway" },
  { code: "NFR", name: "Northeast Frontier Railway" },
  { code: "NWR", name: "North Western Railway" },
  { code: "SR", name: "Southern Railway" },
  { code: "SCR", name: "South Central Railway" },
  { code: "SER", name: "South Eastern Railway" },
  { code: "SECR", name: "South East Central Railway" },
  { code: "SWR", name: "South Western Railway" },
  { code: "WR", name: "Western Railway" },
  { code: "WCR", name: "West Central Railway" },
  { code: "MRK", name: "Metro Railway Kolkata" },
  { code: "SCoR", name: "South Coast Railway", aliases: ["SCOR"] },
];

interface RailwayZonesViewProps {
  stations: StationResponse[];
  source: string;
}

function matchesZone(stationZone: string | null, zone: ZoneInfo): boolean {
  if (!stationZone) return false;
  const normalized = stationZone.trim().toUpperCase();
  return [zone.code, ...(zone.aliases ?? [])].some((code) => code.toUpperCase() === normalized);
}

export function RailwayZonesView({ stations, source }: RailwayZonesViewProps) {
  const [selectedCode, setSelectedCode] = useState<string | null>(null);
  const [stationSearch, setStationSearch] = useState("");
  const [stationLimit, setStationLimit] = useState(80);
  const [selectedStationCode, setSelectedStationCode] = useState<string | null>(null);
  const [stationDetails, setStationDetails] = useState<StationCatalogDetailResponse | null>(null);
  const [stationLoading, setStationLoading] = useState(false);
  const [stationError, setStationError] = useState<string | null>(null);
  const [servicesLoading, setServicesLoading] = useState(false);
  const [selectedTrainCode, setSelectedTrainCode] = useState<string | null>(null);
  const [trainDetails, setTrainDetails] = useState<TrainServiceResponse | null>(null);
  const [trainLoading, setTrainLoading] = useState(false);
  const [trainError, setTrainError] = useState<string | null>(null);

  const summaries = useMemo(() => ZONES.map((zone) => {
    const entries = stations.filter((station) => matchesZone(station.zone, zone));
    return {
      ...zone,
      stations: entries,
      stateCount: new Set(entries.map((station) => station.state).filter(Boolean)).size,
      locatedCount: entries.filter((station) => station.latitude != null && station.longitude != null).length,
    };
  }), [stations]);
  const selected = summaries.find((zone) => zone.code === selectedCode) ?? null;
  const knownCodes = new Set(ZONES.flatMap((zone) => [zone.code, ...(zone.aliases ?? [])].map((code) => code.toUpperCase())));
  const otherLabels = [...new Set(stations
    .map((station) => station.zone?.trim())
    .filter((zone): zone is string => typeof zone === "string" && zone.length > 0)
    .filter((zone) => !knownCodes.has(zone.toUpperCase()) && zone.toUpperCase() !== "KR"))];
  const unassignedCount = stations.filter((station) => !station.zone?.trim() || station.zone.trim() === "?").length;
  const konkanCount = stations.filter((station) => station.zone?.trim().toUpperCase() === "KR").length;
  const selectedStations = selected?.stations.filter((station) =>
    `${station.name} ${station.code} ${station.state ?? ""}`.toLowerCase().includes(stationSearch.trim().toLowerCase()),
  ) ?? [];

  useEffect(() => {
    if (!selectedStationCode) {
      setStationDetails(null);
      setStationError(null);
      setStationLoading(false);
      return;
    }
    const controller = new AbortController();
    setStationLoading(true);
    setStationError(null);
    setStationDetails(null);
    setSelectedTrainCode(null);
    void fetchCatalogStationDetails(selectedStationCode, controller.signal, 0, 24)
      .then(setStationDetails)
      .catch((cause: unknown) => {
        if (!controller.signal.aborted) setStationError(cause instanceof Error ? cause.message : "Station details could not be loaded.");
      })
      .finally(() => { if (!controller.signal.aborted) setStationLoading(false); });
    return () => controller.abort();
  }, [selectedStationCode]);

  useEffect(() => {
    if (!selectedTrainCode) {
      setTrainDetails(null);
      setTrainError(null);
      setTrainLoading(false);
      return;
    }
    const controller = new AbortController();
    setTrainLoading(true);
    setTrainError(null);
    void fetchCatalogTrainDetails(selectedTrainCode, controller.signal)
      .then(setTrainDetails)
      .catch((cause: unknown) => {
        if (!controller.signal.aborted) setTrainError(cause instanceof Error ? cause.message : "Train timetable could not be loaded.");
      })
      .finally(() => { if (!controller.signal.aborted) setTrainLoading(false); });
    return () => controller.abort();
  }, [selectedTrainCode]);

  function chooseZone(zone: (typeof summaries)[number]) {
    setSelectedCode(zone.code);
    setStationSearch("");
    setStationLimit(80);
    setSelectedStationCode(zone.stations[0]?.code ?? null);
  }

  async function loadMoreSchedules() {
    if (!stationDetails || servicesLoading) return;
    const code = stationDetails.station.code;
    const offset = stationDetails.scheduled_services.length;
    setServicesLoading(true);
    try {
      const nextPage = await fetchCatalogStationDetails(code, undefined, offset, 24);
      setStationDetails((current) => current?.station.code === code
        ? { ...current, scheduled_services: [...current.scheduled_services, ...nextPage.scheduled_services] }
        : current);
    } catch (cause) {
      setStationError(cause instanceof Error ? cause.message : "More stopping schedules could not be loaded.");
    } finally {
      setServicesLoading(false);
    }
  }

  return (
    <div className="view-stack zone-explorer">
      <section className="card zone-intro-card">
        <div className="card-header">
          <div>
            <p className="eyebrow">ZONE-WISE EXPLORER</p>
            <h2>Explore Indian Railways by zone</h2>
            <p className="card-subtitle">Select a zone to browse its tagged station records, then open station and train details.</p>
          </div>
          <span className="badge badge-public">{ZONES.length} zones</span>
        </div>
        <div className="zone-coverage-strip">
          <div><span>Station records</span><strong>{stations.length.toLocaleString()}</strong></div>
          <div><span>Records tagged to listed zones</span><strong>{summaries.reduce((sum, zone) => sum + zone.stations.length, 0).toLocaleString()}</strong></div>
          <div><span>Zone not supplied</span><strong>{unassignedCount.toLocaleString()}</strong></div>
          <div><span>Source label: KR</span><strong>{konkanCount.toLocaleString()}</strong></div>
        </div>
        <p className="zone-data-note">Counts describe which station records in the imported snapshot carry a matching zone label. They are not official zone station totals. Records without a label, carrying an unrecognized code{otherLabels.length ? ` (${otherLabels.join(", ")})` : ""}, or tagged KR remain separate and are not reassigned.</p>
      </section>

      <section className="zone-card-grid" aria-label="Railway zones">
        {summaries.map((zone) => (
          <button type="button" className={selectedCode === zone.code ? "zone-card selected" : "zone-card"} key={zone.code} onClick={() => chooseZone(zone)} aria-pressed={selectedCode === zone.code}>
            <span className="zone-card-code">{zone.code}</span>
            <strong>{zone.name}</strong>
            <span className="zone-card-count">{zone.stations.length.toLocaleString()} tagged station records</span>
            <small>{zone.stateCount} states represented · {zone.locatedCount.toLocaleString()} with coordinates</small>
            <span className="zone-card-open">Open stations and details <span aria-hidden="true">→</span></span>
          </button>
        ))}
      </section>

      {selected ? (
        <section className="card zone-station-section">
          <div className="section-toolbar">
            <div><p className="eyebrow">{selected.code} · ZONE STATION RECORDS</p><h2>{selected.name}</h2><p className="card-subtitle">{selected.stations.length.toLocaleString()} records carry this zone label in the snapshot.</p></div>
            <input aria-label={`Search ${selected.name} station records`} value={stationSearch} onChange={(event) => { setStationSearch(event.target.value); setStationLimit(80); }} placeholder="Search station name, code or state" />
          </div>
          {selected.stations.length === 0 ? <p className="state-box state-info">No station records in this snapshot carry this zone code. This may reflect source coverage; it does not mean the zone has no stations.</p> : (
            <div className="zone-detail-layout">
              <div>
                <div className="zone-station-list-heading"><h3>Stations</h3><span>{selectedStations.length.toLocaleString()} matches</span></div>
                <div className="zone-station-grid">
                  {selectedStations.slice(0, stationLimit).map((station) => (
                    <button type="button" key={station.code} aria-pressed={selectedStationCode === station.code} className={selectedStationCode === station.code ? "zone-station-row selected" : "zone-station-row"} onClick={() => setSelectedStationCode(station.code)}>
                      <strong>{station.name}</strong><span>{station.code}</span><small>{station.state ?? "State not listed"}</small>
                    </button>
                  ))}
                </div>
                {selectedStations.length > stationLimit ? <button type="button" className="btn-secondary zone-load-more" onClick={() => setStationLimit((limit) => limit + 80)}>Show more stations ({(selectedStations.length - stationLimit).toLocaleString()} remaining)</button> : null}
                {selectedStations.length === 0 ? <p className="muted-note">No station record matches that search.</p> : null}
              </div>

              <aside className="network-detail-panel zone-station-detail" aria-live="polite">
                {stationLoading ? <p className="muted-note">Loading station details…</p> : null}
                {stationError ? <p className="state-box state-error" role="alert">{stationError}</p> : null}
                {stationDetails ? <>
                  <p className="eyebrow">STATION PROFILE</p>
                  <h3>{stationDetails.station.name}</h3>
                  <p className="station-code-large">{stationDetails.station.code}</p>
                  <dl className="zone-detail-facts">
                    <div><dt>Zone label</dt><dd>{stationDetails.station.zone ?? "Not supplied"}</dd></div>
                    <div><dt>State</dt><dd>{stationDetails.station.state ?? "Not supplied"}</dd></div>
                    <div><dt>Coordinates</dt><dd>{stationDetails.station.latitude != null && stationDetails.station.longitude != null ? `${stationDetails.station.latitude.toFixed(4)}, ${stationDetails.station.longitude.toFixed(4)}` : "Not supplied"}</dd></div>
                    <div><dt>Former station codes</dt><dd>{stationDetails.station.former_codes.join(", ") || "None listed"}</dd></div>
                    <div><dt>Schedules stopping here</dt><dd>{stationDetails.service_count.toLocaleString()}</dd></div>
                    <div><dt>Illustrative adjacent links</dt><dd>{stationDetails.model_link_count.toLocaleString()}</dd></div>
                  </dl>

                  <h4>Train schedules at this station</h4>
                  <p className="muted-note">Showing {stationDetails.scheduled_services.length.toLocaleString()} of {stationDetails.service_count.toLocaleString()} records. Select a train to open its stored route and timetable. Schedule data is static.</p>
                  <div className="zone-service-list">
                    {stationDetails.scheduled_services.map((service) => {
                      const scheduledTime = service.arrival_minute ?? service.departure_minute;
                      return <button type="button" key={service.code} aria-pressed={selectedTrainCode === service.code} className={selectedTrainCode === service.code ? "selected" : ""} onClick={() => setSelectedTrainCode(service.code)}><strong>Train {service.code} · {service.name}</strong><span>{service.service_type} · {scheduledTime == null ? "time not supplied" : formatScheduleMinute(scheduledTime)}</span></button>;
                    })}
                  </div>
                  {stationDetails.scheduled_services.length < stationDetails.service_count ? <button type="button" className="btn-secondary zone-load-more" disabled={servicesLoading} onClick={() => void loadMoreSchedules()}>{servicesLoading ? "Loading schedules…" : `Load next 24 schedules (${(stationDetails.service_count - stationDetails.scheduled_services.length).toLocaleString()} remaining)`}</button> : null}

                  {stationDetails.model_links.length ? <details className="zone-model-link-details"><summary>Show adjacent model links</summary><div className="zone-model-links">{stationDetails.model_links.slice(0, 5).map((link) => <span key={link.code}>{link.from_station_code} ↔ {link.to_station_code} · {link.distance_km.toFixed(1)} km estimate</span>)}</div><p className="muted-note">These are illustrative graph links inferred for the model, not verified railway track geometry.</p></details> : null}

                  {selectedTrainCode ? <section className="zone-train-profile">
                    <h4>Train {selectedTrainCode} details</h4>
                    {trainLoading ? <p className="muted-note">Loading full stored timetable…</p> : null}
                    {trainError ? <p className="state-box state-error" role="alert">{trainError}</p> : null}
                    {trainDetails ? <>
                      <strong>{trainDetails.name}</strong>
                      <p className="muted-note">{trainDetails.service_type} · {trainDetails.full_origin_name} → {trainDetails.full_destination_name} · {trainDetails.stops.length.toLocaleString()} stored stops · snapshot {trainDetails.schedule_as_of}{trainDetails.is_partial_route ? " · route slice" : ""}</p>
                      <div className="table-wrap zone-train-stops"><table><thead><tr><th>#</th><th>Stop</th><th>Arrival</th><th>Departure</th><th>Est. km</th></tr></thead><tbody>
                        {trainDetails.stops.map((stop) => {
                          const stopStation = stations.find((item) => item.code === stop.station_code);
                          return <tr key={`${trainDetails.code}-${stop.sequence}`}><td>{stop.sequence}</td><td>{stopStation?.name ?? stop.station_code} ({stop.station_code})</td><td>{stop.arrival_minute == null ? "Origin" : formatScheduleMinute(stop.arrival_minute)}</td><td>{stop.departure_minute == null ? "Destination" : formatScheduleMinute(stop.departure_minute)}</td><td>{stop.cumulative_distance_km.toFixed(1)}</td></tr>;
                        })}
                      </tbody></table></div>
                    </> : null}
                  </section> : null}
                </> : null}
                {!stationLoading && !stationError && !stationDetails ? <p className="muted-note">Choose a station to load its profile and train details.</p> : null}
              </aside>
            </div>
          )}
        </section>
      ) : (
        <section className="card zone-empty-state"><strong>Select a zone to explore its station records</strong><span>Zone cards open a searchable station list and a detailed station/train panel.</span></section>
      )}

      <p className="zone-source-note">Zone labels are taken from the station metadata in the <a href={source} target="_blank" rel="noreferrer">public dataset snapshot ↗</a>. This catalogue is static and may be incomplete or out of date.</p>
    </div>
  );
}
