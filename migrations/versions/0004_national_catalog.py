"""Allow distinct Indian stations that share a display name."""

import sqlalchemy as sa
from alembic import op

revision = "0004_national_catalog"
down_revision = "0003_station_service_details"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint("uq_stations_name", "stations", type_="unique")
    for table, name, expression in (
        (
            "train_services",
            "ck_train_services_valid_arrival_minute",
            "scheduled_arrival_minute > scheduled_departure_minute "
            "AND scheduled_arrival_minute < 20160",
        ),
        (
            "train_stops",
            "ck_train_stops_valid_arrival",
            "arrival_minute IS NULL OR (arrival_minute >= 0 AND arrival_minute < 20160)",
        ),
        (
            "train_stops",
            "ck_train_stops_valid_departure",
            "departure_minute IS NULL OR (departure_minute >= 0 AND departure_minute < 20160)",
        ),
    ):
        op.drop_constraint(name, table, type_="check")
        op.create_check_constraint(name, table, expression)


def downgrade() -> None:
    connection = op.get_bind()
    duplicate_name = connection.execute(
        sa.text("SELECT name FROM stations GROUP BY name HAVING COUNT(*) > 1 LIMIT 1")
    ).first()
    long_service = connection.execute(
        sa.text("SELECT code FROM train_services WHERE scheduled_arrival_minute >= 2880 LIMIT 1")
    ).first()
    long_stop = connection.execute(
        sa.text(
            "SELECT train_service_code FROM train_stops "
            "WHERE arrival_minute >= 2880 OR departure_minute >= 2880 LIMIT 1"
        )
    ).first()
    if duplicate_name or long_service or long_stop:
        raise RuntimeError(
            "Cannot downgrade the national catalogue migration while duplicate station names "
            "or multi-day timetable values are present."
        )

    for table, name, expression in (
        (
            "train_services",
            "ck_train_services_valid_arrival_minute",
            "scheduled_arrival_minute > scheduled_departure_minute "
            "AND scheduled_arrival_minute < 2880",
        ),
        (
            "train_stops",
            "ck_train_stops_valid_arrival",
            "arrival_minute IS NULL OR (arrival_minute >= 0 AND arrival_minute < 2880)",
        ),
        (
            "train_stops",
            "ck_train_stops_valid_departure",
            "departure_minute IS NULL OR (departure_minute >= 0 AND departure_minute < 2880)",
        ),
    ):
        op.drop_constraint(name, table, type_="check")
        op.create_check_constraint(name, table, expression)
    op.create_unique_constraint("uq_stations_name", "stations", ["name"])
