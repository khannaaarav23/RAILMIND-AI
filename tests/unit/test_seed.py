import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from railmind_ai.persistence.models import Station, TrackSegment, TrainService
from railmind_ai.persistence.seed import SeedSummary, seed_demo_data


def test_seed_is_repeatable(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        first = seed_demo_data(session)
        second = seed_demo_data(session)

        assert first == second == SeedSummary(stations=4, track_segments=3, train_services=2)
        assert session.scalar(select(func.count()).select_from(Station)) == 4
        assert session.scalar(select(func.count()).select_from(TrackSegment)) == 3
        assert session.scalar(select(func.count()).select_from(TrainService)) == 2


def test_seed_uses_only_synthetic_corridor_names(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        names = session.scalars(select(Station.name).order_by(Station.code)).all()

    assert names == [
        "Demo Junction A",
        "Demo Junction B",
        "Demo Junction C",
        "Demo Junction D",
    ]

def test_segment_rejects_a_station_loop(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        session.add(
            TrackSegment(
                code="SEG-INVALID",
                from_station_code="DM-A",
                to_station_code="DM-A",
                distance_km=1,
                max_speed_kph=40,
                track_count=1,
                bidirectional=True,
            )
        )
        with pytest.raises(IntegrityError):
            session.flush()
        session.rollback()
