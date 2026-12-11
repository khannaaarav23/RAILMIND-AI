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

    async def request_endpoints() -> tuple[httpx.Response, httpx.Response, httpx.Response]:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            analytics = await client.get("/api/v1/analytics/demo")
            copilot = await client.get(
                "/api/v1/copilot/demo",
                params={"question": "How did the delay to SVC-001 propagate?"},
            )
            unsupported = await client.get(
                "/api/v1/copilot/demo", params={"question": "What is the weather today?"}
            )
            return analytics, copilot, unsupported

    try:
        analytics, copilot, unsupported = asyncio.run(request_endpoints())
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert analytics.status_code == 200
    payload = analytics.json()
    assert payload["data_scope"] == "synthetic"
    assert payload["baseline"]["service_count"] == 2
    assert payload["baseline"]["event_count"] == 14
    assert payload["disruption_scenarios"][0]["service_impacts"][1]["impact_type"] == (
        "propagated_delay"
    )
    assert payload["disruption_scenarios"][1]["cancelled_service_count"] == 1

    assert copilot.status_code == 200
    answer = copilot.json()
    assert answer["answered"] is True
    assert answer["intent"] == "delay_propagation"
    assert "7.44 minutes" in answer["answer"]
    assert answer["evidence"]
    assert "synthetic" in answer["data_scope"]

    assert unsupported.status_code == 200
    assert unsupported.json()["answered"] is False
    assert unsupported.json()["intent"] == "unsupported"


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
