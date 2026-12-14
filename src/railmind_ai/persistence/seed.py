"""Load curated test data or the compressed nationwide public catalogue."""

import gzip
import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import delete, insert
from sqlalchemy.orm import Session

from railmind_ai.persistence.database import get_engine
from railmind_ai.persistence.models import Station, TrackSegment, TrainService, TrainStop


@dataclass(frozen=True, slots=True)
class SeedSummary:
    """Counts of imported railway records."""

    stations: int
    track_segments: int
    train_services: int


def _read_snapshot(path: Path) -> dict[str, Any]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as source:
        return json.load(source)


def _snapshot_path(filename: str) -> Path:
    """Find a bundled data file in the working tree or deployment directory."""
    working_tree_path = Path.cwd() / "data" / filename
    if working_tree_path.is_file():
        return working_tree_path
    return Path(__file__).resolve().parents[3] / "data" / filename


def _seed_snapshot(
    session: Session,
    snapshot: dict[str, Any],
    *,
    active_service_codes: set[str] | None = None,
) -> SeedSummary:
    stations = snapshot["stations"]
    segments = snapshot["track_segments"]
    services = snapshot["train_services"]
    active_codes = (
        active_service_codes
        if active_service_codes is not None
        else {service["code"] for service in services}
    )

    station_rows = [
        {
            "code": station["code"],
            "name": station["name"],
            "corridor_order": station["corridor_order"],
            "state": station.get("state"),
            "zone": station.get("zone"),
            "latitude": station.get("latitude"),
            "longitude": station.get("longitude"),
            "former_codes": ",".join(station.get("former_codes", [])) or None,
        }
        for station in stations
    ]
    segment_rows = [
        {
            "code": segment["code"],
            "from_station_code": segment["from_station_code"],
            "to_station_code": segment["to_station_code"],
            "distance_km": Decimal(str(segment["distance_km"])),
            "max_speed_kph": segment["max_speed_kph"],
            "track_count": segment["track_count"],
            "bidirectional": segment["bidirectional"],
        }
        for segment in segments
    ]
    service_rows = [
        {
            "code": service["code"],
            "name": service["name"],
            "service_type": service["service_type"],
            "full_origin_name": service["full_origin_name"],
            "full_destination_name": service["full_destination_name"],
            "is_partial_route": service["is_partial_route"],
            "schedule_source": service["schedule_source"],
            "schedule_as_of": service["schedule_as_of"],
            "origin_station_code": service["origin_station_code"],
            "destination_station_code": service["destination_station_code"],
            "scheduled_departure_minute": service["scheduled_departure_minute"],
            "scheduled_arrival_minute": service["scheduled_arrival_minute"],
            "is_active": service["code"] in active_codes,
        }
        for service in services
    ]

    with session.begin():
        # A seed refresh replaces the catalogue snapshot but deliberately leaves
        # local viewer/editor/admin accounts and all their role assignments alone.
        session.execute(delete(TrainStop))
        session.execute(delete(TrainService))
        session.execute(delete(TrackSegment))
        session.execute(delete(Station))
        if station_rows:
            session.execute(insert(Station), station_rows)
        if segment_rows:
            session.execute(insert(TrackSegment), segment_rows)
        if service_rows:
            session.execute(insert(TrainService), service_rows)

        stop_batch: list[dict[str, Any]] = []
        for service in services:
            for stop in service["stops"]:
                stop_batch.append(
                    {
                        "train_service_code": service["code"],
                        "sequence": stop["sequence"],
                        "station_code": stop["station_code"],
                        "arrival_minute": stop["arrival_minute"],
                        "departure_minute": stop["departure_minute"],
                        "cumulative_distance_km": Decimal(str(stop["cumulative_distance_km"])),
                    }
                )
                if len(stop_batch) >= 1500:
                    session.execute(insert(TrainStop), stop_batch)
                    stop_batch.clear()
        if stop_batch:
            session.execute(insert(TrainStop), stop_batch)

    return SeedSummary(
        stations=len(stations),
        track_segments=len(segments),
        train_services=len(services),
    )


def seed_demo_data(session: Session) -> SeedSummary:
    """Seed the small, stable snapshot used by unit tests and fast demos."""
    path = _snapshot_path("public_railway_snapshot.json")
    return _seed_snapshot(session, _read_snapshot(path))


def seed_national_catalog(session: Session) -> SeedSummary:
    """Seed the full downloaded CC0 source snapshot; keeps accounts unchanged."""
    path = _snapshot_path("public_railway_national_snapshot.json.gz")
    snapshot = _read_snapshot(path)
    active_codes = set(snapshot["snapshot"].get("active_simulation_service_codes", []))
    return _seed_snapshot(session, snapshot, active_service_codes=active_codes)


def main() -> None:
    """Seed the configured local database with the nationwide catalogue."""
    from sqlalchemy.orm import Session as DatabaseSession

    engine = get_engine()
    try:
        with DatabaseSession(engine) as session:
            summary = seed_national_catalog(session)
        print(
            "Seeded the downloaded public nationwide timetable catalogue: "
            f"{summary.stations} stations, {summary.track_segments} illustrative links, "
            f"{summary.train_services} train schedules. Existing user accounts were preserved."
        )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
