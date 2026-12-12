from sqlalchemy.orm import Session

from railmind_ai.analytics.demo import create_demo_run_bundle
from railmind_ai.analytics.metrics import summarize_disruption, summarize_simulation
from railmind_ai.api.simulation_inputs import load_simulation_inputs
from railmind_ai.persistence.seed import seed_demo_data
from railmind_ai.simulation.engine import SimulationResult, TrainRun


def test_baseline_metrics_reconcile_to_synthetic_runs(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        inputs = load_simulation_inputs(session)

    runs = create_demo_run_bundle(*inputs)
    metrics = summarize_simulation(runs.baseline)

    assert metrics.service_count == 24
    assert metrics.event_count == len(runs.baseline.events) > 100
    assert metrics.average_running_minutes > 0
    assert metrics.average_absolute_schedule_deviation_minutes >= 0
    assert (
        metrics.early_service_count + metrics.on_time_service_count + metrics.late_service_count
        == 24
    )
    assert sum(count for _, count in metrics.event_counts) == metrics.event_count


def test_disruption_metrics_match_per_service_impact_records(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)
        inputs = load_simulation_inputs(session)

    runs = create_demo_run_bundle(*inputs)
    delay_summary = summarize_disruption(runs.disruption_scenarios[0])
    closure_summary = summarize_disruption(runs.disruption_scenarios[1])

    assert delay_summary.service_count == 24
    assert delay_summary.average_arrival_change_minutes is not None
    assert dict(delay_summary.impact_counts)["direct_delay"] == 1
    assert dict(delay_summary.impact_counts)["propagated_delay"] >= 1
    assert closure_summary.cancelled_service_count == 2
    assert closure_summary.completed_service_count == 22


def test_punctuality_tolerance_counts_exactly_five_minutes_as_on_time() -> None:
    def make_run(train_code: str, deviation: float) -> TrainRun:
        return TrainRun(
            train_code=train_code,
            route_station_codes=("A", "B"),
            scheduled_departure_minute=0,
            simulated_departure_minute=0.0,
            injected_departure_delay_minutes=0,
            scheduled_arrival_minute=60,
            simulated_arrival_minute=60.0 + deviation,
            running_minutes=20.0,
            schedule_deviation_minutes=deviation,
        )

    result = SimulationResult(
        services=(make_run("EARLY", -5.01), make_run("ON-TIME", 5.0), make_run("LATE", 5.01)),
        events=(),
    )
    metrics = summarize_simulation(result)

    assert [service.punctuality_status for service in metrics.services] == [
        "early",
        "on_time",
        "late",
    ]
    assert metrics.early_service_count == 1
    assert metrics.on_time_service_count == 1
    assert metrics.late_service_count == 1
