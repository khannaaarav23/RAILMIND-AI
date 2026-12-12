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

        assert first == second == SeedSummary(stations=59, track_segments=103, train_services=24)
        assert session.scalar(select(func.count()).select_from(Station)) == 59
        assert session.scalar(select(func.count()).select_from(TrackSegment)) == 103
        assert session.scalar(select(func.count()).select_from(TrainService)) == 24


def test_seed_uses_public_station_names_and_real_timetable_identity(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        names = session.scalars(select(Station.name).order_by(Station.corridor_order)).all()

    assert "Hazrat Nizamuddin" in names
    assert "Agra Cantt." in names
    assert "Rani Kamalapati" in names
    assert len(names) == 59


def test_segment_rejects_a_station_loop(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        session.add(
            TrackSegment(
                code="SEG-INVALID",
                from_station_code="NZM",
                to_station_code="NZM",
                distance_km=1,
                max_speed_kph=40,
                track_count=1,
                bidirectional=True,
            )
        )
        with pytest.raises(IntegrityError):
            session.flush()
        session.rollback()
