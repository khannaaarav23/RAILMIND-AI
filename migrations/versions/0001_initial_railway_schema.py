"""Create the synthetic railway network and timetable tables."""

import sqlalchemy as sa
from alembic import op

revision = "0001_network"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "stations",
        sa.Column("code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.PrimaryKeyConstraint("code"),
        sa.UniqueConstraint("name", name="uq_stations_name"),
    )
    op.create_table(
        "track_segments",
        sa.Column("code", sa.String(length=24), nullable=False),
        sa.Column("from_station_code", sa.String(length=16), nullable=False),
        sa.Column("to_station_code", sa.String(length=16), nullable=False),
        sa.Column("distance_km", sa.Numeric(precision=8, scale=3), nullable=False),
        sa.Column("max_speed_kph", sa.SmallInteger(), nullable=False),
        sa.Column("track_count", sa.SmallInteger(), nullable=False),
        sa.Column(
            "bidirectional",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "from_station_code <> to_station_code",
            name="ck_track_segments_distinct_stations",
        ),
        sa.CheckConstraint("distance_km > 0", name="ck_track_segments_positive_length"),
        sa.CheckConstraint("max_speed_kph > 0", name="ck_track_segments_positive_speed"),
        sa.CheckConstraint("track_count >= 1", name="ck_track_segments_positive_track_count"),
        sa.ForeignKeyConstraint(
            ["from_station_code"],
            ["stations.code"],
            name="fk_track_segments_from_station",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["to_station_code"],
            ["stations.code"],
            name="fk_track_segments_to_station",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("code"),
        sa.UniqueConstraint(
            "from_station_code",
            "to_station_code",
            name="uq_track_segments_direction",
        ),
    )
    op.create_index(
        "ix_track_segments_from_station_code",
        "track_segments",
        ["from_station_code"],
    )
    op.create_index(
        "ix_track_segments_to_station_code",
        "track_segments",
        ["to_station_code"],
    )
    op.create_table(
        "train_services",
        sa.Column("code", sa.String(length=24), nullable=False),
        sa.Column("origin_station_code", sa.String(length=16), nullable=False),
        sa.Column("destination_station_code", sa.String(length=16), nullable=False),
        sa.Column("scheduled_departure_minute", sa.SmallInteger(), nullable=False),
        sa.Column("scheduled_arrival_minute", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.CheckConstraint(
            "origin_station_code <> destination_station_code",
            name="ck_train_services_distinct_stations",
        ),
        sa.CheckConstraint(
            "scheduled_departure_minute >= 0 AND scheduled_departure_minute < 1440",
            name="ck_train_services_valid_departure_minute",
        ),
        sa.CheckConstraint(
            "scheduled_arrival_minute > scheduled_departure_minute "
            "AND scheduled_arrival_minute < 2880",
            name="ck_train_services_valid_arrival_minute",
        ),
        sa.ForeignKeyConstraint(
            ["origin_station_code"],
            ["stations.code"],
            name="fk_train_services_origin_station",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["destination_station_code"],
            ["stations.code"],
            name="fk_train_services_destination_station",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("code"),
    )
    op.create_index(
        "ix_train_services_origin_station_code",
        "train_services",
        ["origin_station_code"],
    )
    op.create_index(
        "ix_train_services_destination_station_code",
        "train_services",
        ["destination_station_code"],
    )


def downgrade() -> None:
    op.drop_index("ix_train_services_destination_station_code", table_name="train_services")
    op.drop_index("ix_train_services_origin_station_code", table_name="train_services")
    op.drop_table("train_services")
    op.drop_index("ix_track_segments_to_station_code", table_name="track_segments")
    op.drop_index("ix_track_segments_from_station_code", table_name="track_segments")
    op.drop_table("track_segments")
    op.drop_table("stations")
