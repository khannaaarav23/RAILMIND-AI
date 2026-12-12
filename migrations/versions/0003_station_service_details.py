"""Add public station geography and train route provenance fields."""

import sqlalchemy as sa
from alembic import op

revision = "0003_station_service_details"
down_revision = "0002_timetable_auth"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("stations", sa.Column("state", sa.String(length=80), nullable=True))
    op.add_column("stations", sa.Column("zone", sa.String(length=80), nullable=True))
    op.add_column("stations", sa.Column("latitude", sa.Numeric(9, 6), nullable=True))
    op.add_column("stations", sa.Column("longitude", sa.Numeric(9, 6), nullable=True))
    op.add_column("stations", sa.Column("former_codes", sa.String(length=80), nullable=True))
    op.add_column(
        "train_services",
        sa.Column("service_type", sa.String(length=48), nullable=False, server_default="Express"),
    )
    op.add_column(
        "train_services",
        sa.Column("full_origin_name", sa.String(length=160), nullable=False, server_default=""),
    )
    op.add_column(
        "train_services",
        sa.Column(
            "full_destination_name", sa.String(length=160), nullable=False, server_default=""
        ),
    )
    op.add_column(
        "train_services",
        sa.Column("is_partial_route", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("train_services", "is_partial_route")
    op.drop_column("train_services", "full_destination_name")
    op.drop_column("train_services", "full_origin_name")
    op.drop_column("train_services", "service_type")
    op.drop_column("stations", "former_codes")
    op.drop_column("stations", "longitude")
    op.drop_column("stations", "latitude")
    op.drop_column("stations", "zone")
    op.drop_column("stations", "state")
