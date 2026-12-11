import asyncio

import httpx

from railmind_ai.api.main import app


def test_inspection_demo_endpoint_returns_synthetic_provenance() -> None:
    async def request_demo() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.get("/api/v1/inspection/demo")

    response = asyncio.run(request_demo())

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["samples"]) == 2
    assert all(sample["source_type"] == "synthetic" for sample in payload["samples"])
    assert payload["samples"][0]["findings"] == []
    assert len(payload["samples"][1]["findings"]) == 1
    assert payload["samples"][1]["detector_id"] == "numpy-dark-line-heuristic-v1"
    assert payload["samples"][1]["source_reference"].startswith("generated:")
