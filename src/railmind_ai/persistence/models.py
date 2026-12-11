"""SQLAlchemy models for the synthetic railway network and timetable."""

from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from railmind_ai.persistence.base import Base


class Station(Base):
    """A fictional station in the demo railway network."""

    __tablename__ = "stations"
    __table_args__ = (UniqueConstraint("name", name="uq_stations_name"),)

    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)


class TrackSegment(Base):
    """A synthetic physical track link between two stations."""

    __tablename__ = "track_segments"
    __table_args__ = (
        UniqueConstraint(
            "from_station_code",
            "to_station_code",
            name="uq_track_segments_direction",
        ),
        CheckConstraint(
            "from_station_code <> to_station_code",
            name="ck_track_segments_distinct_stations",
        ),
        CheckConstraint("distance_km > 0", name="ck_track_segments_positive_length"),
        CheckConstraint("max_speed_kph > 0", name="ck_track_segments_positive_speed"),
        CheckConstraint("track_count >= 1", name="ck_track_segments_positive_track_count"),
        Index("ix_track_segments_from_station_code", "from_station_code"),
        Index("ix_track_segments_to_station_code", "to_station_code"),
    )

    code: Mapped[str] = mapped_column(String(24), primary_key=True)
    from_station_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("stations.code", ondelete="RESTRICT", name="fk_track_segments_from_station"),
        nullable=False,
    )
    to_station_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("stations.code", ondelete="RESTRICT", name="fk_track_segments_to_station"),
        nullable=False,
    )
    distance_km: Mapped[Decimal] = mapped_column(Numeric(8, 3), nullable=False)
    max_speed_kph: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    track_count: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=1)
    bidirectional: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
    )


class TrainService(Base):
    """A synthetic scheduled train service for the demo corridor."""

    __tablename__ = "train_services"
    __table_args__ = (
        CheckConstraint(
            "origin_station_code <> destination_station_code",
            name="ck_train_services_distinct_stations",
        ),
        CheckConstraint(
            "scheduled_departure_minute >= 0 AND scheduled_departure_minute < 1440",
            name="ck_train_services_valid_departure_minute",
        ),
        CheckConstraint(
            "scheduled_arrival_minute > scheduled_departure_minute "
            "AND scheduled_arrival_minute < 2880",
            name="ck_train_services_valid_arrival_minute",
        ),
        Index("ix_train_services_origin_station_code", "origin_station_code"),
        Index("ix_train_services_destination_station_code", "destination_station_code"),
    )

    code: Mapped[str] = mapped_column(String(24), primary_key=True)
    origin_station_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("stations.code", ondelete="RESTRICT", name="fk_train_services_origin_station"),
        nullable=False,
    )
    destination_station_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey(
            "stations.code",
            ondelete="RESTRICT",
            name="fk_train_services_destination_station",
        ),
        nullable=False,
    )
    scheduled_departure_minute: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    scheduled_arrival_minute: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
    )
