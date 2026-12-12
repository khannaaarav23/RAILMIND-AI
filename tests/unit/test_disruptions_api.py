import asyncio

import httpx
from sqlalchemy.orm import Session

from railmind_ai.api.main import app
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.seed import seed_demo_data


def test_disruption_demo_endpoint_compares_delay_and_block_scenarios(sqlite_engine) -> None:
    with Session(sqlite_engine) as session:
        seed_demo_data(session)

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session

    async def request_demo() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.get("/api/v1/disruptions/demo")

    try:
        response = asyncio.run(request_demo())
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["scenarios"]) == 2

    delay_impacts = {impact["train_code"]: impact for impact in payload["scenarios"][0]["impacts"]}
    assert delay_impacts["20171"]["impact_type"] == "direct_delay"
    assert delay_impacts["20171"]["arrival_change_minutes"] == 20
    assert len(delay_impacts) == 24
    assert (
        sum(impact["impact_type"] == "propagated_delay" for impact in delay_impacts.values()) >= 1
    )

    block_impacts = {impact["train_code"]: impact for impact in payload["scenarios"][1]["impacts"]}
    assert len(block_impacts) == 24
    assert block_impacts["20171"]["status"] == "cancelled"
    assert block_impacts["20172"]["status"] == "cancelled"
