import type { NetworkResponse, TrackSegmentResponse } from "../types/api";
import { formatMinuteOfDay } from "../utils/format";

interface CorridorViewProps {
  network: NetworkResponse;
}

function buildOrderedStations(network: NetworkResponse) {
  return network.stations;
}

function findSegmentBetween(
  segments: TrackSegmentResponse[],
  fromCode: string,
  toCode: string,
): TrackSegmentResponse | undefined {
  return segments.find(
    (seg) =>
      (seg.from_station_code === fromCode && seg.to_station_code === toCode) ||
      (seg.bidirectional && seg.from_station_code === toCode && seg.to_station_code === fromCode),
  );
}

export function CorridorView({ network }: CorridorViewProps) {
  const orderedStations = buildOrderedStations(network);
  const totalDistance = network.track_segments.reduce((acc, s) => acc + s.distance_km, 0);

  return (
    <div className="view-stack">
      <div className="kpi-grid">
        <div className="kpi-card">
          <span className="kpi-label">Stations</span>
          <strong className="kpi-value">{network.stations.length}</strong>
          <span className="kpi-sub">Seeded fictional corridor nodes</span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Track Segments</span>
          <strong className="kpi-value">{network.track_segments.length}</strong>
          <span className="kpi-sub">{totalDistance.toFixed(2)} route-km total</span>
        </div>
        <div className="kpi-card">
          <span className="kpi-label">Timetable Services</span>
          <strong className="kpi-value">{network.train_services.length}</strong>
          <span className="kpi-sub">
            {network.train_services.filter((s) => s.is_active).length} active synthetic services
          </span>
        </div>
      </div>

      <section className="card">
        <div className="card-header">
          <div>
            <h2>Corridor Schematic</h2>
            <p className="card-subtitle">
              Topology read from <code>GET /api/v1/network</code>. Double lines denote 2-track
              segments; single line denotes a 1-track bottleneck.
            </p>
          </div>
          <span className="badge badge-synthetic">Synthetic Topology</span>
        </div>

        <div className="corridor-diagram" role="img" aria-label="Synthetic railway corridor schematic">
          {orderedStations.map((station, idx) => {
            const nextStation = orderedStations[idx + 1];
            const segment = nextStation
              ? findSegmentBetween(network.track_segments, station.code, nextStation.code)
              : undefined;

            return (
              <div className="corridor-node-group" key={station.code}>
                <div className="station-node">
                  <span className="station-dot" aria-hidden="true" />
                  <span className="station-code">{station.code}</span>
                  <span className="station-name">{station.name}</span>
                </div>

                {segment ? (
                  <div className="segment-connector">
                    <div className="segment-meta-top">
                      <strong>{segment.code}</strong>
                      <span>
                        {segment.track_count === 1 ? "Single track" : `${segment.track_count} tracks`}
                      </span>
                    </div>
                    <div
                      className={
                        segment.track_count >= 2
                          ? "track-line track-double"
                          : "track-line track-single"
                      }
                      aria-hidden="true"
                    />
                    <div className="segment-meta-bottom">
                      <span>{segment.distance_km} km</span>
                      <span>{segment.max_speed_kph} km/h</span>
                      <span>{segment.bidirectional ? "Bidirectional" : "One-way"}</span>
                    </div>
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      </section>

      <div className="two-col-grid">
        <section className="card">
          <div className="card-header">
            <h3>Track Segments</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Segment</th>
                  <th>Endpoints</th>
                  <th>Distance</th>
                  <th>Max Speed</th>
                  <th>Tracks</th>
                </tr>
              </thead>
              <tbody>
                {network.track_segments.map((seg) => (
                  <tr key={seg.code}>
                    <td>
                      <code>{seg.code}</code>
                    </td>
                    <td>
                      {seg.from_station_code} ↔ {seg.to_station_code}
                    </td>
                    <td>{seg.distance_km.toFixed(2)} km</td>
                    <td>{seg.max_speed_kph} km/h</td>
                    <td>
                      <span
                        className={
                          seg.track_count === 1 ? "badge badge-warn" : "badge badge-neutral"
                        }
                      >
                        {seg.track_count} {seg.track_count === 1 ? "track" : "tracks"}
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
            <h3>Synthetic Timetable</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Service</th>
                  <th>Origin → Dest</th>
                  <th>Sched. Dep</th>
                  <th>Sched. Arr</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {network.train_services.map((svc) => (
                  <tr key={svc.code}>
                    <td>
                      <code>{svc.code}</code>
                    </td>
                    <td>
                      {svc.origin_station_code} → {svc.destination_station_code}
                    </td>
                    <td>{formatMinuteOfDay(svc.scheduled_departure_minute)}</td>
                    <td>{formatMinuteOfDay(svc.scheduled_arrival_minute)}</td>
                    <td>
                      <span
                        className={svc.is_active ? "badge badge-ok" : "badge badge-neutral"}
                      >
                        {svc.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
