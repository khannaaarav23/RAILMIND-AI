"""Shared runner for the fixed synthetic analytics and copilot examples."""

from dataclasses import dataclass

from railmind_ai.disruptions.engine import (
    DEMO_DISRUPTION_SCENARIOS,
    DisruptionResult,
    run_disruption_scenario,
)
from railmind_ai.simulation.engine import (
    SimulationResult,
    StationNode,
    TrackLink,
    TrainPlan,
    simulate_timetable,
)


@dataclass(frozen=True, slots=True)
class DemoRunBundle:
    """The baseline and built-in scenarios used by analytics and the copilot."""

    baseline: SimulationResult
    disruption_scenarios: tuple[DisruptionResult, ...]


def create_demo_run_bundle(
    stations: tuple[StationNode, ...],
    track_links: tuple[TrackLink, ...],
    train_plans: tuple[TrainPlan, ...],
) -> DemoRunBundle:
    """Run the seeded baseline and each approved demo disruption scenario."""
    baseline = simulate_timetable(
        stations,
        track_links,
        train_plans,
        enforce_track_capacity=True,
    )
    scenarios = tuple(
        run_disruption_scenario(stations, track_links, train_plans, scenario)
        for scenario in DEMO_DISRUPTION_SCENARIOS
    )
    return DemoRunBundle(baseline=baseline, disruption_scenarios=scenarios)
