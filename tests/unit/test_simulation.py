import pytest

from railmind_ai.simulation.engine import (
    SimulationInputError,
    StationNode,
    TrackLink,
    TrainPlan,
    simulate_timetable,
)


@pytest.fixture
def demo_inputs():
    stations = tuple(StationNode(code=f"DM-{letter}") for letter in "ABCD")
    track_links = (
        TrackLink("SEG-A-B", "DM-A", "DM-B", 12.5, 80, True),
        TrackLink("SEG-B-C", "DM-B", "DM-C", 17.25, 100, True),
        TrackLink("SEG-C-D", "DM-C", "DM-D", 10.75, 80, True),
    )
    train_plans = (
        TrainPlan("SVC-001", "DM-A", "DM-D", 480, 540),
        TrainPlan("SVC-002", "DM-B", "DM-D", 510, 570),
    )
    return stations, track_links, train_plans


def test_simulation_is_repeatable_and_uses_fastest_route(demo_inputs) -> None:
    first = simulate_timetable(*demo_inputs)
    second = simulate_timetable(*demo_inputs)

    assert first == second
    assert [run.train_code for run in first.services] == ["SVC-001", "SVC-002"]
    assert first.services[0].route_station_codes == ("DM-A", "DM-B", "DM-C", "DM-D")
    assert first.services[0].simulated_arrival_minute == pytest.approx(507.79)
    assert first.services[0].schedule_deviation_minutes == pytest.approx(-32.21)
    assert first.events[0].event_type == "departure"
    assert first.events[-1].event_type == "arrival"


def test_simulation_supports_reverse_travel_on_bidirectional_links(demo_inputs) -> None:
    stations, track_links, _ = demo_inputs
    reverse_plan = (TrainPlan("SVC-REV", "DM-D", "DM-A", 600, 660),)

    result = simulate_timetable(stations, track_links, reverse_plan)

    assert result.services[0].route_station_codes == ("DM-D", "DM-C", "DM-B", "DM-A")
    assert result.services[0].running_minutes == pytest.approx(27.79)


def test_simulation_rejects_services_without_a_route() -> None:
    stations = (StationNode("DM-A"), StationNode("DM-B"), StationNode("DM-C"))
    track_links = (TrackLink("SEG-A-B", "DM-A", "DM-B", 8.0, 80, False),)
    service = TrainPlan("SVC-ISOLATED", "DM-A", "DM-C", 480, 540)

    with pytest.raises(SimulationInputError, match="No route"):
        simulate_timetable(stations, track_links, (service,))
