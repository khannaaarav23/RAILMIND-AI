"""SQLAlchemy models for the synthetic railway network and timetable."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from railmind_ai.persistence.base import Base


class Station(Base):
    """A station represented in the locally seeded corridor snapshot."""

    __tablename__ = "stations"
    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    corridor_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    state: Mapped[str | None] = mapped_column(String(80))
    zone: Mapped[str | None] = mapped_column(String(80))
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    former_codes: Mapped[str | None] = mapped_column(String(80))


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
    """A public train service with a published timetable snapshot."""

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
            "AND scheduled_arrival_minute < 20160",
            name="ck_train_services_valid_arrival_minute",
        ),
        Index("ix_train_services_origin_station_code", "origin_station_code"),
        Index("ix_train_services_destination_station_code", "destination_station_code"),
    )

    code: Mapped[str] = mapped_column(String(24), primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    service_type: Mapped[str] = mapped_column(String(48), nullable=False, default="Express")
    full_origin_name: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    full_destination_name: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    is_partial_route: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    schedule_source: Mapped[str] = mapped_column(String(500), nullable=False)
    schedule_as_of: Mapped[str] = mapped_column(String(20), nullable=False)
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


class TrainStop(Base):
    """One published arrival/departure point in a service timetable."""

    __tablename__ = "train_stops"
    __table_args__ = (
        UniqueConstraint("train_service_code", "sequence", name="uq_train_stops_sequence"),
        CheckConstraint("sequence >= 0", name="ck_train_stops_nonnegative_sequence"),
        CheckConstraint(
            "arrival_minute IS NULL OR (arrival_minute >= 0 AND arrival_minute < 20160)",
            name="ck_train_stops_valid_arrival",
        ),
        CheckConstraint(
            "departure_minute IS NULL OR (departure_minute >= 0 AND departure_minute < 20160)",
            name="ck_train_stops_valid_departure",
        ),
    )

    train_service_code: Mapped[str] = mapped_column(
        String(24),
        ForeignKey("train_services.code", ondelete="CASCADE"),
        primary_key=True,
    )
    sequence: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    station_code: Mapped[str] = mapped_column(
        String(16),
        ForeignKey("stations.code", ondelete="RESTRICT"),
        nullable=False,
    )
    arrival_minute: Mapped[int | None] = mapped_column(SmallInteger)
    departure_minute: Mapped[int | None] = mapped_column(SmallInteger)
    cumulative_distance_km: Mapped[Decimal] = mapped_column(Numeric(8, 3), nullable=False)


class User(Base):
    """Local RAILMIND account; all new signups begin as read-only viewers."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('viewer', 'admin')", name="ck_users_role"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False, default="viewer")
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
