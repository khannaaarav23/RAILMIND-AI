"""Idempotently seed a small fictional corridor for local development."""

from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.orm import Session

from railmind_ai.persistence.database import get_engine
from railmind_ai.persistence.models import Station, TrackSegment, TrainService

DEMO_STATIONS = (
    ("DM-A", "Demo Junction A"),
    ("DM-B", "Demo Junction B"),
    ("DM-C", "Demo Junction C"),
    ("DM-D", "Demo Junction D"),
)

DEMO_SEGMENTS = (
    ("SEG-A-B", "DM-A", "DM-B", Decimal("12.500"), 80, 2, True),
    ("SEG-B-C", "DM-B", "DM-C", Decimal("17.250"), 100, 2, True),
    ("SEG-C-D", "DM-C", "DM-D", Decimal("10.750"), 80, 1, True),
)

DEMO_SERVICES = (
    ("SVC-001", "DM-A", "DM-D", 480, 540, True),
    ("SVC-002", "DM-B", "DM-D", 510, 570, True),
)


@dataclass(frozen=True, slots=True)
class SeedSummary:
    """Counts of the stable synthetic records inserted or updated."""

    stations: int
    track_segments: int
    train_services: int


def seed_demo_data(session: Session) -> SeedSummary:
    """Insert or update the fixed demo records without creating duplicates."""
    with session.begin():
        for code, name in DEMO_STATIONS:
            session.merge(Station(code=code, name=name))
        session.flush()

        for code, from_code, to_code, distance, speed, tracks, bidirectional in DEMO_SEGMENTS:
            session.merge(
                TrackSegment(
                    code=code,
                    from_station_code=from_code,
                    to_station_code=to_code,
                    distance_km=distance,
                    max_speed_kph=speed,
                    track_count=tracks,
                    bidirectional=bidirectional,
                )
            )
        session.flush()

        for code, origin, destination, departure, arrival, active in DEMO_SERVICES:
            session.merge(
                TrainService(
                    code=code,
                    origin_station_code=origin,
                    destination_station_code=destination,
                    scheduled_departure_minute=departure,
                    scheduled_arrival_minute=arrival,
                    is_active=active,
                )
            )

    return SeedSummary(
        stations=len(DEMO_STATIONS),
        track_segments=len(DEMO_SEGMENTS),
        train_services=len(DEMO_SERVICES),
    )


def main() -> None:
    """Run the seed against the configured database."""
    from sqlalchemy.orm import Session as DatabaseSession

    engine = get_engine()
    try:
        with DatabaseSession(engine) as session:
            summary = seed_demo_data(session)
        print(
            "Seeded synthetic corridor: "
            f"{summary.stations} stations, "
            f"{summary.track_segments} track segments, "
            f"{summary.train_services} train services."
        )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
