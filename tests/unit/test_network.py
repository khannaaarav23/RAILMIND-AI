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
    assert len(payload["stations"]) == 59
    assert len(payload["track_segments"]) == 103
    assert len(payload["train_services"]) == 24
    assert any(
        station["code"] == "NZM" and station["latitude"] is not None
        for station in payload["stations"]
    )
    vande_bharat = next(
        service for service in payload["train_services"] if service["code"] == "20171"
    )
    assert vande_bharat["service_type"] == "Vande Bharat"
    assert vande_bharat["full_origin_name"] == "Rani Kamalapati"
    assert len(vande_bharat["stops"]) == 5
    assert vande_bharat["schedule_as_of"] == "2026-12-11"
