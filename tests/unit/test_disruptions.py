import pytest

from railmind_ai.disruptions.engine import (
    DisruptionInputError,
    DisruptionScenario,
    run_disruption_scenario,
)
from railmind_ai.simulation.engine import StationNode, TrackLink, TrainPlan


def _demo_inputs():
    stations = tuple(StationNode(code=f"DM-{letter}") for letter in "ABCD")
    track_links = (
        TrackLink("SEG-A-B", "DM-A", "DM-B", 12.5, 80, True, 2),
        TrackLink("SEG-B-C", "DM-B", "DM-C", 17.25, 100, True, 2),
        TrackLink("SEG-C-D", "DM-C", "DM-D", 10.75, 80, True, 1),
    )
    train_plans = (
        TrainPlan("SVC-001", "DM-A", "DM-D", 480, 540),
        TrainPlan("SVC-002", "DM-B", "DM-D", 510, 570),
    )
    return stations, track_links, train_plans


def test_departure_delay_propagates_through_single_track_segment() -> None:
    result = run_disruption_scenario(
        *_demo_inputs(),
        DisruptionScenario(
            name="Delay SVC-001",
            departure_delays_minutes=(("SVC-001", 20),),
        ),
    )
    impacts = {impact.train_code: impact for impact in result.impacts}
    wait = next(
        event
        for event in result.disrupted.events
        if event.event_type == "segment_wait"
    )

    assert impacts["SVC-001"].impact_type == "direct_delay"
    assert impacts["SVC-001"].arrival_change_minutes == pytest.approx(20)
    assert impacts["SVC-002"].impact_type == "propagated_delay"
    assert impacts["SVC-002"].arrival_change_minutes == pytest.approx(7.44)
    assert wait.train_code == "SVC-002"
    assert wait.segment_code == "SEG-C-D"


def test_blocked_segment_cancels_only_services_without_an_alternate_route() -> None:
    result = run_disruption_scenario(
        *_demo_inputs(),
        DisruptionScenario(
            name="Block first segment",
            blocked_segment_codes=("SEG-A-B",),
        ),
    )
    impacts = {impact.train_code: impact for impact in result.impacts}

    assert impacts["SVC-001"].status == "cancelled"
    assert impacts["SVC-001"].impact_type == "cancelled"
    assert impacts["SVC-002"].status == "completed"
    assert impacts["SVC-002"].impact_type == "unaffected"
    assert [run.train_code for run in result.disrupted.services] == ["SVC-002"]


def test_disruption_rejects_unknown_segment_codes() -> None:
    with pytest.raises(DisruptionInputError, match="Unknown track segment"):
        run_disruption_scenario(
            *_demo_inputs(),
            DisruptionScenario(
                name="Unknown closure",
                blocked_segment_codes=("SEG-MISSING",),
            ),
        )
