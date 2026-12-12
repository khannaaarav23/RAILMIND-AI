"""Add published timetable stops and local viewer/editor/admin accounts."""

import sqlalchemy as sa
from alembic import op

revision = "0002_timetable_auth"
down_revision = "0001_network"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "stations",
        sa.Column("corridor_order", sa.SmallInteger(), nullable=False, server_default="0"),
    )
    op.add_column(
        "train_services",
        sa.Column("name", sa.String(length=160), nullable=False, server_default=""),
    )
    op.add_column(
        "train_services",
        sa.Column("schedule_source", sa.String(length=500), nullable=False, server_default=""),
    )
    op.add_column(
        "train_services",
        sa.Column("schedule_as_of", sa.String(length=20), nullable=False, server_default=""),
    )
    op.create_table(
        "train_stops",
        sa.Column("train_service_code", sa.String(length=24), nullable=False),
        sa.Column("sequence", sa.SmallInteger(), nullable=False),
        sa.Column("station_code", sa.String(length=16), nullable=False),
        sa.Column("arrival_minute", sa.SmallInteger(), nullable=True),
        sa.Column("departure_minute", sa.SmallInteger(), nullable=True),
        sa.Column("cumulative_distance_km", sa.Numeric(precision=8, scale=3), nullable=False),
        sa.CheckConstraint("sequence >= 0", name="ck_train_stops_nonnegative_sequence"),
        sa.CheckConstraint(
            "arrival_minute IS NULL OR (arrival_minute >= 0 AND arrival_minute < 2880)",
            name="ck_train_stops_valid_arrival",
        ),
        sa.CheckConstraint(
            "departure_minute IS NULL OR (departure_minute >= 0 AND departure_minute < 2880)",
            name="ck_train_stops_valid_departure",
        ),
        sa.ForeignKeyConstraint(["station_code"], ["stations.code"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["train_service_code"], ["train_services.code"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("train_service_code", "sequence"),
        sa.UniqueConstraint("train_service_code", "sequence", name="uq_train_stops_sequence"),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("display_name", sa.String(length=80), nullable=False),
        sa.Column("password_hash", sa.String(length=512), nullable=False),
        sa.Column("role", sa.String(length=16), server_default="viewer", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint("role IN ('viewer', 'editor', 'admin')", name="ck_users_role"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )


def downgrade() -> None:
    op.drop_table("users")
    op.drop_table("train_stops")
    op.drop_column("train_services", "schedule_as_of")
    op.drop_column("train_services", "schedule_source")
    op.drop_column("train_services", "name")
    op.drop_column("stations", "corridor_order")
