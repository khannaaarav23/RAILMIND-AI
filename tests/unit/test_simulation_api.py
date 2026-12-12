import asyncio

import httpx
from sqlalchemy.orm import Session

from railmind_ai.api.main import app
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.seed import seed_demo_data


def test_demo_simulation_endpoint_returns_repeatable_timeline(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    async def request_simulation() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.get("/api/v1/simulation/demo")

    try:
        first = asyncio.run(request_simulation())
        second = asyncio.run(request_simulation())
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert first.status_code == 200
    assert first.json() == second.json()
    payload = first.json()
    assert len(payload["services"]) == 24
    assert len(payload["events"]) > 100
    assert any(service["train_code"] == "20171" for service in payload["services"])
    assert payload["events"][0]["event_type"] == "departure"
    assert payload["events"][-1]["event_type"] == "arrival"
