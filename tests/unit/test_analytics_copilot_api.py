import asyncio

import httpx
from sqlalchemy.orm import Session

from railmind_ai.api.main import app
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.seed import seed_demo_data


def test_analytics_and_copilot_endpoints_are_grounded_in_seeded_demo(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    async def request_endpoints() -> tuple[
        httpx.Response,
        httpx.Response,
        httpx.Response,
        httpx.Response,
        httpx.Response,
        httpx.Response,
    ]:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            analytics = await client.get("/api/v1/analytics/demo")
            copilot = await client.get(
                "/api/v1/copilot/demo",
                params={"question": "How did the modeled delay to train 20171 affect train 20172?"},
            )
            unsupported = await client.get(
                "/api/v1/copilot/demo", params={"question": "What is the weather today?"}
            )
            station = await client.get(
                "/api/v1/copilot/demo", params={"question": "What trains stop at Agra Cantt.?"}
            )
            gwalior = await client.get(
                "/api/v1/copilot/demo", params={"question": "Show Gwalior Junction station details"}
            )
            closure = await client.get(
                "/api/v1/copilot/demo", params={"question": "What happens if SEG-RKMP-VGLJ fails?"}
            )
            return analytics, copilot, unsupported, station, gwalior, closure

    try:
        analytics, copilot, unsupported, station, gwalior, closure = asyncio.run(
            request_endpoints()
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert analytics.status_code == 200
    payload = analytics.json()
    assert payload["data_scope"] == "public_timetable_and_simulated_results"
    assert payload["baseline"]["service_count"] == 24
    assert payload["baseline"]["event_count"] > 100
    assert len(payload["disruption_scenarios"][0]["service_impacts"]) == 24
    assert payload["disruption_scenarios"][1]["cancelled_service_count"] >= 1

    assert copilot.status_code == 200
    answer = copilot.json()
    assert answer["answered"] is True
    assert answer["intent"] == "delay_propagation"
    assert "modeled" in answer["answer"].casefold()
    assert answer["evidence"]
    assert "public timetable" in answer["data_scope"].casefold()

    assert unsupported.status_code == 200
    assert unsupported.json()["answered"] is False
    assert unsupported.json()["intent"] == "unsupported"
    assert station.status_code == 200
    assert station.json()["answered"] is True
    assert station.json()["intent"] == "station_details"
    assert "Agra" in station.json()["answer"]

    assert gwalior.status_code == 200
    assert gwalior.json()["answered"] is True
    assert gwalior.json()["intent"] == "station_details"
    assert "Gwalior Junction (GWL)" in gwalior.json()["answer"]

    assert closure.status_code == 200
    assert closure.json()["answered"] is True
    assert closure.json()["intent"] == "segment_closure"
    assert "SEG-RKMP-VGLJ" in closure.json()["answer"]


def test_copilot_rejects_question_outside_length_bounds(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    async def request_invalid_question() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.get("/api/v1/copilot/demo", params={"question": "x" * 201})

    try:
        response = asyncio.run(request_invalid_question())
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 422


def test_copilot_station_matching_ignores_lowercase_english_words() -> None:
    from railmind_ai.copilot.assistant import match_station
    from railmind_ai.schemas.network import (
        NationalCatalogSummaryResponse,
        NetworkResponse,
        StationResponse,
    )

    network = NetworkResponse(
        stations=[
            StationResponse(code="AND", name="Andampaliam", corridor_order=0),
            StationResponse(code="AT", name="Asnoti", corridor_order=1),
            StationResponse(code="THE", name="Thawe Junction", corridor_order=2),
            StationResponse(code="JUNC", name="Junc", corridor_order=3),
            StationResponse(code="AGC", name="Agra Cantt", corridor_order=4),
            StationResponse(code="GWL", name="Gwalior Jn", corridor_order=5),
        ],
        track_segments=[],
        train_services=[],
        catalog=NationalCatalogSummaryResponse(
            snapshot_as_of="2026-12-11",
            station_count=6,
            model_link_count=0,
            train_schedule_count=0,
            timetable_stop_count=0,
            simulation_service_count=0,
            dataset_source="https://github.com/datameet/railways",
            license="CC0 1.0",
            data_note="Test fixture.",
            model_note="Test fixture.",
        ),
    )

    assert match_station("How many stations and trains are in this network?", network) is None
    assert match_station("What are the timetable snapshot dates and sources?", network) is None
    assert match_station("What trains stop at Agra Cantt.?", network).code == "AGC"
    assert match_station("Show Gwalior Junction station details", network).code == "GWL"
    assert match_station("Show details for AT", network).code == "AT"
