import asyncio

import httpx
from sqlalchemy.orm import Session

from railmind_ai.api.main import app
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.seed import seed_demo_data


def test_network_endpoint_returns_seeded_corridor(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    async def request_network() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.get("/api/v1/network")

    try:
        response = asyncio.run(request_network())
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["stations"]) == 4
    assert len(payload["track_segments"]) == 3
    assert len(payload["train_services"]) == 2
    assert payload["stations"][0]["code"] == "DM-A"
