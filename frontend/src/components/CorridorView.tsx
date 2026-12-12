import { type MouseEvent, useEffect, useMemo, useRef, useState } from "react";

import {
  fetchCatalogStationDetails,
  fetchCatalogTrainDetails,
  searchCatalogTrains,
} from "../api/client";
import type {
  CatalogTrainItemResponse,
  CatalogTrainPageResponse,
  NetworkResponse,
  StationCatalogDetailResponse,
  StationResponse,
  TrainServiceResponse,
  TrackSegmentResponse,
} from "../types/api";
import { formatScheduleMinute } from "../utils/format";

interface CorridorViewProps {
  network: NetworkResponse;
}

interface NationalMapProps {
  stations: StationResponse[];
  links: TrackSegmentResponse[];
  selectedStationCode: string;
  onSelectStation: (code: string) => void;
  showLinks: boolean;
}

interface MapPoint {
  station: StationResponse;
  x: number;
  y: number;
}

function NationalMap({ stations, links, selectedStationCode, onSelectStation, showLinks }: NationalMapProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const pointRef = useRef<MapPoint[]>([]);

  useEffect(() => {
    const canvasElement = canvasRef.current;
    if (!canvasElement) return;
    const parentElement = canvasElement.parentElement;
    const drawingContext = canvasElement.getContext("2d");
    if (!parentElement || !drawingContext) return;
    const canvas = canvasElement;
    const parent = parentElement;
    const context = drawingContext;

    function render() {
      const width = Math.max(320, parent.clientWidth);
      const height = 600;
      const ratio = window.devicePixelRatio || 1;
      canvas.width = Math.floor(width * ratio);
      canvas.height = Math.floor(height * ratio);
      canvas.style.height = `${height}px`;
      context.setTransform(ratio, 0, 0, ratio, 0, 0);

      const dark = canvas.closest("[data-theme]")?.getAttribute("data-theme") === "dark";
      context.fillStyle = dark ? "#10232d" : "#f2f7f8";
      context.fillRect(0, 0, width, height);
      context.strokeStyle = dark ? "rgba(142, 191, 199, .08)" : "rgba(23, 89, 109, .09)";
      context.lineWidth = 1;
      for (let x = 0; x < width; x += 38) {
        context.beginPath(); context.moveTo(x, 0); context.lineTo(x, height); context.stroke();
      }
      for (let y = 0; y < height; y += 38) {
        context.beginPath(); context.moveTo(0, y); context.lineTo(width, y); context.stroke();
      }

      const located = stations.filter((station) => station.latitude != null && station.longitude != null);
      if (located.length === 0) {
        pointRef.current = [];
        return;
      }
      const longitudes = located.map((station) => station.longitude as number);
      const latitudes = located.map((station) => station.latitude as number);
      const minLongitude = Math.min(...longitudes), maxLongitude = Math.max(...longitudes);
      const minLatitude = Math.min(...latitudes), maxLatitude = Math.max(...latitudes);
      const padX = 24, padY = 28;
      const longitudeSpan = Math.max(0.1, maxLongitude - minLongitude);
      const latitudeSpan = Math.max(0.1, maxLatitude - minLatitude);
      const scale = Math.min((width - padX * 2) / longitudeSpan, (height - padY * 2) / latitudeSpan);
      const mapWidth = longitudeSpan * scale;
      const mapHeight = latitudeSpan * scale;
      const originX = (width - mapWidth) / 2;
      const originY = (height - mapHeight) / 2;
      const project = (station: StationResponse) => ({
        x: originX + ((station.longitude as number) - minLongitude) * scale,
        y: originY + (maxLatitude - (station.latitude as number)) * scale,
      });
      const byCode = new Map<string, MapPoint>();
      for (const station of located) {
        const point = project(station);
        byCode.set(station.code, { station, ...point });
      }

      if (showLinks) {
        context.lineWidth = 0.65;
        context.strokeStyle = dark ? "rgba(96, 190, 190, .12)" : "rgba(16, 112, 133, .13)";
        context.beginPath();
        for (const link of links) {
          const from = byCode.get(link.from_station_code), to = byCode.get(link.to_station_code);
          if (!from || !to) continue;
          context.moveTo(from.x, from.y); context.lineTo(to.x, to.y);
        }
        context.stroke();
      }

      for (const point of byCode.values()) {
        context.beginPath();
        context.fillStyle = point.station.code === selectedStationCode
          ? (dark ? "#ffd37b" : "#ba5c24")
          : (dark ? "#70c7c2" : "#145f77");
        context.arc(point.x, point.y, point.station.code === selectedStationCode ? 4.6 : 1.7, 0, Math.PI * 2);
        context.fill();
      }
      const selected = byCode.get(selectedStationCode);
      if (selected) {
        context.font = "600 12px Segoe UI, sans-serif";
        context.fillStyle = dark ? "#f6f7f8" : "#102a3a";
        context.fillText(`${selected.station.name} · ${selected.station.code}`, Math.min(width - 210, selected.x + 10), Math.max(17, selected.y - 9));
      }
      pointRef.current = [...byCode.values()];
    }

    const observer = new ResizeObserver(render);
    observer.observe(parent);
    const themeHost = canvas.closest("[data-theme]");
    const themeObserver = themeHost ? new MutationObserver(render) : null;
    if (themeHost && themeObserver) {
      themeObserver.observe(themeHost, { attributes: true, attributeFilter: ["data-theme"] });
    }
    render();
    return () => {
      observer.disconnect();
      themeObserver?.disconnect();
    };
  }, [stations, links, selectedStationCode, showLinks]);

  function findStation(event: MouseEvent<HTMLCanvasElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    const x = event.clientX - rect.left, y = event.clientY - rect.top;
    let closest: MapPoint | null = null, distance = 13 * 13;
    for (const point of pointRef.current) {
      const next = (point.x - x) ** 2 + (point.y - y) ** 2;
      if (next < distance) { closest = point; distance = next; }
    }
    return closest;
  }

  return (
    <canvas
      ref={canvasRef}
      className="national-map-canvas"
      role="img"
      aria-label="Clickable map of station coordinates and inferred timetable connections across India"
      onClick={(event) => { const point = findStation(event); if (point) onSelectStation(point.station.code); }}
      onPointerMove={(event) => { const point = findStation(event); event.currentTarget.title = point ? `${point.station.name} (${point.station.code})` : ""; }}
    />
  );
}

export function CorridorView({ network }: CorridorViewProps) {
  const stations = useMemo(
    () => [...network.stations].sort((left, right) => left.corridor_order - right.corridor_order),
    [network.stations],
  );
  const [stationQuery, setStationQuery] = useState("");
  const [trainQuery, setTrainQuery] = useState("");
  const [trainOffset, setTrainOffset] = useState(0);
  const [selectedStationCode, setSelectedStationCode] = useState(stations[0]?.code ?? "");
  const [selectedTrainCode, setSelectedTrainCode] = useState<string | null>(null);
  const [showMapLinks, setShowMapLinks] = useState(false);
  const [stationDetails, setStationDetails] = useState<StationCatalogDetailResponse | null>(null);
  const [trainDetails, setTrainDetails] = useState<TrainServiceResponse | null>(null);
  const [trainPage, setTrainPage] = useState<CatalogTrainPageResponse | null>(null);
  const [stationLoading, setStationLoading] = useState(false);
  const [trainLoading, setTrainLoading] = useState(false);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [stationError, setStationError] = useState<string | null>(null);
  const [trainError, setTrainError] = useState<string | null>(null);
  const selectedStation = stationDetails?.station ?? stations.find((station) => station.code === selectedStationCode);
  const stationByCode = useMemo(() => new Map(stations.map((station) => [station.code, station])), [stations]);

  const visibleStations = useMemo(() => {
    const query = stationQuery.trim().toLowerCase();
    const filtered = query
      ? stations.filter((station) =>
          `${station.name} ${station.code} ${station.former_codes.join(" ")} ${station.state ?? ""} ${station.zone ?? ""}`
            .toLowerCase()
            .includes(query),
        )
      : stations;
    return { filtered, shown: filtered.slice(0, query ? 100 : 80) };
  }, [stations, stationQuery]);

  useEffect(() => {
    if (!selectedStationCode) return;
    const controller = new AbortController();
    setStationLoading(true); setStationError(null); setStationDetails(null);
    void fetchCatalogStationDetails(selectedStationCode, controller.signal)
      .then(setStationDetails)
      .catch((error: unknown) => { if (!controller.signal.aborted) setStationError(error instanceof Error ? error.message : "Station details could not be loaded."); })
      .finally(() => { if (!controller.signal.aborted) setStationLoading(false); });
    return () => controller.abort();
  }, [selectedStationCode]);

  useEffect(() => {
    const controller = new AbortController();
    const timer = window.setTimeout(() => {
      setCatalogLoading(true); setCatalogError(null);
      void searchCatalogTrains(trainQuery, trainOffset, 60, controller.signal)
        .then(setTrainPage)
        .catch((error: unknown) => { if (!controller.signal.aborted) setCatalogError(error instanceof Error ? error.message : "Train catalogue could not be loaded."); })
        .finally(() => { if (!controller.signal.aborted) setCatalogLoading(false); });
    }, 180);
    return () => { window.clearTimeout(timer); controller.abort(); };
  }, [trainQuery, trainOffset]);

  useEffect(() => {
    if (!selectedTrainCode) { setTrainDetails(null); setTrainError(null); return; }
    const controller = new AbortController();
    setTrainLoading(true); setTrainError(null); setTrainDetails(null);
    void fetchCatalogTrainDetails(selectedTrainCode, controller.signal)
      .then(setTrainDetails)
      .catch((error: unknown) => { if (!controller.signal.aborted) setTrainError(error instanceof Error ? error.message : "Train details could not be loaded."); })
      .finally(() => { if (!controller.signal.aborted) setTrainLoading(false); });
    return () => controller.abort();
  }, [selectedTrainCode]);

  const currentPage = trainPage ? Math.floor(trainPage.offset / trainPage.limit) + 1 : 1;
  const pageCount = trainPage ? Math.max(1, Math.ceil(trainPage.total / trainPage.limit)) : 1;

  return (
    <div className="view-stack national-catalogue">
      <div className="kpi-grid">
        <div className="kpi-card"><span className="kpi-label">Public station records</span><strong className="kpi-value">{network.catalog.station_count.toLocaleString()}</strong><span className="kpi-sub">Source station names and coordinates</span></div>
        <div className="kpi-card"><span className="kpi-label">Train schedules</span><strong className="kpi-value">{network.catalog.train_schedule_count.toLocaleString()}</strong><span className="kpi-sub">Searchable static route records</span></div>
        <div className="kpi-card"><span className="kpi-label">Timetable stops</span><strong className="kpi-value">{network.catalog.timetable_stop_count.toLocaleString()}</strong><span className="kpi-sub">Across the imported schedule snapshot</span></div>
        <div className="kpi-card"><span className="kpi-label">Simulation examples</span><strong className="kpi-value">{network.catalog.simulation_service_count}</strong><span className="kpi-sub">A bounded model subset</span></div>
      </div>

      <section className="card">
        <div className="card-header">
          <div>
            <p className="eyebrow">NATIONAL PUBLIC DATA EXPLORER</p>
            <h2>India rail stations & train schedules</h2>
            <p className="card-subtitle">Browse the station points and static train routes represented in the imported public snapshot. Select a station on the map or search either directory.</p>
          </div>
          <a className="source-link" href={network.catalog.dataset_source} target="_blank" rel="noreferrer">Open dataset source ↗</a>
        </div>

        <div className="national-map-layout">
          <div className="national-map-frame">
            <div className="national-map-toolbar"><div><strong>Station geography</strong><span>Proportional latitude/longitude projection</span></div><label><input type="checkbox" checked={showMapLinks} onChange={(event) => setShowMapLinks(event.target.checked)} />Show illustrative links</label></div>
            <NationalMap stations={stations} links={network.track_segments} selectedStationCode={selectedStationCode} onSelectStation={setSelectedStationCode} showLinks={showMapLinks} />
            <div className="map-legend">{showMapLinks ? <span><i className="map-legend-line" />Illustrative timetable links</span> : null}<span><i className="map-legend-dot" />Station source coordinate</span><span>{stations.filter((station) => station.latitude != null && station.longitude != null).length.toLocaleString()} plotted stations</span></div>
          </div>
          <aside className="network-detail-panel national-station-panel" aria-live="polite">
            {stationLoading ? <p className="muted-note">Loading station details…</p> : null}
            {stationError ? <p className="state-box state-error">{stationError}</p> : null}
            {selectedStation ? <>
              <span className="eyebrow">STATION DETAILS</span>
              <h3>{selectedStation.name}</h3>
              <p className="station-code-large">{selectedStation.code}{selectedStation.former_codes.length ? <small>Former code: {selectedStation.former_codes.join(", ")}</small> : null}</p>
              <div className="detail-chip-row">{selectedStation.state ? <span className="badge badge-neutral">{selectedStation.state}</span> : null}{selectedStation.zone ? <span className="badge badge-neutral">Zone {selectedStation.zone}</span> : null}</div>
              <p className="muted-note">{selectedStation.latitude != null && selectedStation.longitude != null ? `Approx. public coordinates: ${selectedStation.latitude.toFixed(4)}, ${selectedStation.longitude.toFixed(4)}` : "The source does not include coordinates for this station."}</p>
              <h4>
                Inferred adjacent links · {stationDetails?.model_link_count ?? "…"}
                {stationDetails && stationDetails.model_link_count > 5 ? " (first 5)" : ""}
              </h4>
              <ul className="compact-list">{stationDetails?.model_links.slice(0, 5).map((link) => <li key={link.code}><strong>{link.from_station_code} ↔ {link.to_station_code}</strong><span>{link.distance_km.toFixed(1)} km estimated</span></li>)}</ul>
              <h4>
                Schedules stopping here · {stationDetails?.service_count.toLocaleString() ?? "…"}
                {stationDetails && stationDetails.service_count > 8 ? " (sample 8)" : ""}
              </h4>
              <ul className="compact-list">{stationDetails?.scheduled_services.slice(0, 8).map((service) => {
                const minute = service.arrival_minute ?? service.departure_minute;
                return <li key={service.code}><button type="button" className="text-action" onClick={() => setSelectedTrainCode(service.code)}><strong>{service.code}</strong> · {service.name}</button><span>{minute == null ? "—" : formatScheduleMinute(minute)}</span></li>;
              })}</ul>
            </> : null}
          </aside>
        </div>

        <div className="station-directory">
          <div className="section-toolbar"><div><h3>Station directory</h3><p className="card-subtitle">Showing {visibleStations.shown.length.toLocaleString()} of {visibleStations.filtered.length.toLocaleString()} matches · select a station to open details.</p></div><input aria-label="Search stations" value={stationQuery} onChange={(event) => setStationQuery(event.target.value)} placeholder="Search station name, code, state or zone" /></div>
          <div className="station-pill-list">{visibleStations.shown.map((station) => <button type="button" key={station.code} className={station.code === selectedStationCode ? "station-pill active" : "station-pill"} onClick={() => setSelectedStationCode(station.code)}><strong>{station.code}</strong><span>{station.name}</span></button>)}</div>
          {visibleStations.filtered.length > visibleStations.shown.length ? <p className="muted-note">Refine your search to see more matches.</p> : null}
        </div>
      </section>

      <section className="card">
        <div className="card-header">
          <div><p className="eyebrow">TRAIN DIRECTORY</p><h2>Search train numbers & routes</h2><p className="card-subtitle">Train cards include their published number and full route where the source provides one. Select a card to open its stored stop timetable.</p></div>
          <span className="badge badge-public">Static schedule · not live</span>
        </div>
        <div className="section-toolbar train-search-toolbar"><p className="muted-note">{trainPage?.total.toLocaleString() ?? "…"} schedule records · page {currentPage} of {pageCount}</p><input aria-label="Search train number or name" value={trainQuery} onChange={(event) => { setTrainQuery(event.target.value); setTrainOffset(0); }} placeholder="Search train number, name, type or endpoints" /></div>
        {catalogLoading ? <p className="muted-note">Searching public train schedules…</p> : null}
        {catalogError ? <p className="state-box state-error">{catalogError}</p> : null}
        <div className="service-card-grid">{trainPage?.items.map((service: CatalogTrainItemResponse) => <button type="button" className={service.code === selectedTrainCode ? "service-select-card active" : "service-select-card"} key={service.code} onClick={() => setSelectedTrainCode(service.code)}><span className="service-number">TRAIN NO. {service.code}</span><strong>{service.name}</strong><span>{service.service_type} · {service.stop_count} stops</span><small>{service.full_origin_name} → {service.full_destination_name}</small>{service.is_simulation_example ? <span className="simulation-tag">Simulation example</span> : null}</button>)}</div>
        {trainPage && trainPage.total === 0 && !catalogLoading ? <p className="muted-note">No train number or name matched that search.</p> : null}
        {trainPage && trainPage.total > trainPage.limit ? <div className="catalog-pagination"><button type="button" className="btn-secondary" disabled={trainOffset === 0} onClick={() => setTrainOffset(Math.max(0, trainOffset - trainPage.limit))}>Previous</button><span>Page {currentPage} of {pageCount}</span><button type="button" className="btn-secondary" disabled={trainOffset + trainPage.limit >= trainPage.total} onClick={() => setTrainOffset(trainOffset + trainPage.limit)}>Next</button></div> : null}

        {selectedTrainCode ? <article className="service-timetable expanded-service" aria-live="polite">
          {trainLoading ? <p className="muted-note">Loading train {selectedTrainCode}…</p> : null}
          {trainError ? <p className="state-box state-error">{trainError}</p> : null}
          {trainDetails ? <>
            <div className="service-heading"><div><span className="service-number">TRAIN NO. {trainDetails.code}</span><h3>{trainDetails.name}</h3><p>{trainDetails.full_origin_name} → {trainDetails.full_destination_name}</p></div><a href={trainDetails.schedule_source} target="_blank" rel="noreferrer">Open source ↗</a></div>
            {trainDetails.is_partial_route ? <div className="state-box state-info">The record contains a route slice, not the complete published route.</div> : null}
            <div className="table-wrap train-stop-table-wrap"><table><thead><tr><th>Stop</th><th>Arrival</th><th>Departure</th><th>Estimated route distance</th></tr></thead><tbody>{trainDetails.stops.map((stop) => {
              const station = stationByCode.get(stop.station_code);
              return <tr key={`${trainDetails.code}-${stop.sequence}`}><td><button type="button" className="text-action" onClick={() => setSelectedStationCode(stop.station_code)}>{station?.name ?? stop.station_code} ({stop.station_code})</button></td><td>{stop.arrival_minute == null ? "Origin" : formatScheduleMinute(stop.arrival_minute)}</td><td>{stop.departure_minute == null ? "Destination" : formatScheduleMinute(stop.departure_minute)}</td><td>{stop.cumulative_distance_km.toFixed(1)} km</td></tr>;
            })}</tbody></table></div>
            <p className="muted-note">Snapshot packaged {trainDetails.schedule_as_of}. The source does not state record-level validity dates, and this app does not check live status.</p>
          </> : null}
        </article> : null}
      </section>

      <section className="card card-muted national-data-limits">
        <p><strong>Data coverage:</strong> {network.catalog.data_note}</p>
        <p><strong>Map/model limits:</strong> {network.catalog.model_note}</p>
        <p><strong>Simulation:</strong> {network.catalog.simulation_service_count} selected services only; national catalogue trains outside that group remain searchable but are not run together as an operations simulation.</p>
        <p><strong>Source:</strong> <a href={network.catalog.dataset_source} target="_blank" rel="noreferrer">DataMeet Indian Railways dataset</a> · {network.catalog.license} · imported {network.catalog.snapshot_as_of ?? "date not supplied"}.</p>
      </section>
    </div>
  );
}
