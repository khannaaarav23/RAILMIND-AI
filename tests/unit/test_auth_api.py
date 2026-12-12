"""Authentication and role checks for the local dashboard accounts."""

import asyncio
from collections.abc import Callable

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from railmind_ai.api.main import app
from railmind_ai.auth.security import hash_password
from railmind_ai.core.config import get_settings
from railmind_ai.persistence.database import get_session
from railmind_ai.persistence.models import TrainService, TrainStop, User
from railmind_ai.persistence.seed import seed_demo_data


def _make_request(method: str, path: str, **kwargs) -> httpx.Response:
    async def send() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send())


def test_signup_is_viewer_only_and_data_routes_require_sign_in(auth_request: Callable) -> None:
    assert auth_request("GET", "/api/v1/network").status_code == 401

    signup = auth_request(
        "POST",
        "/api/v1/auth/signup",
        json={
            "display_name": "Aarav",
            "email": "Aarav@example.com",
            "password": "a-long-test-password",
        },
    )
    assert signup.status_code == 201
    account = signup.json()
    assert account["email"] == "aarav@example.com"
    assert account["role"] == "viewer"
    assert "password_hash" not in account

    login = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={"email": "aarav@example.com", "password": "a-long-test-password"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    assert auth_request("GET", "/api/v1/auth/me", headers=headers).json()["role"] == "viewer"
    assert auth_request("GET", "/api/v1/network", headers=headers).status_code == 200


def test_signup_rejects_elevated_role_and_duplicate_email(auth_request: Callable) -> None:
    body = {
        "display_name": "Aarav",
        "email": "aarav@example.com",
        "password": "a-long-test-password",
    }
    elevated = auth_request("POST", "/api/v1/auth/signup", json={**body, "role": "admin"})
    assert elevated.status_code == 422
    editor_role = auth_request("POST", "/api/v1/auth/signup", json={**body, "role": "editor"})
    assert editor_role.status_code == 422

    assert auth_request("POST", "/api/v1/auth/signup", json=body).status_code == 201
    duplicate = auth_request("POST", "/api/v1/auth/signup", json=body)
    assert duplicate.status_code == 409

    bad_login = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={"email": body["email"], "password": "wrong-password"},
    )
    assert bad_login.status_code == 401


def test_admin_role_management_and_last_admin_protection(auth_request: Callable) -> None:
    engine = auth_request.sqlite_engine
    with Session(engine) as session:
        seed_demo_data(session)
        viewer = User(
            email="viewer@example.com",
            display_name="Viewer",
            password_hash=hash_password("viewer-test-password"),
            role="viewer",
        )
        admin = User(
            email="admin@example.com",
            display_name="Admin",
            password_hash=hash_password("admin-test-password"),
            role="admin",
        )
        session.add_all([viewer, admin])
        session.commit()
        viewer_id, admin_id = viewer.id, admin.id

    viewer_token = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={"email": "viewer@example.com", "password": "viewer-test-password"},
    ).json()["access_token"]
    admin_token = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin-test-password"},
    ).json()["access_token"]
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    assert auth_request("GET", "/api/v1/admin/users", headers=viewer_headers).status_code == 403
    run_payload = {
        "name": "Test delay",
        "departure_delays_minutes": {"20171": 20},
        "blocked_segment_codes": [],
    }
    assert (
        auth_request(
            "POST", "/api/v1/disruptions/run", headers=viewer_headers, json=run_payload
        ).status_code
        == 403
    )
    listed = auth_request("GET", "/api/v1/admin/users", headers=admin_headers)
    assert listed.status_code == 200
    changed = auth_request(
        "PATCH",
        f"/api/v1/admin/users/{viewer_id}/role",
        headers=admin_headers,
        json={"role": "admin"},
    )
    assert changed.status_code == 200
    assert changed.json()["role"] == "admin"
    custom_run = auth_request(
        "POST", "/api/v1/disruptions/run", headers=viewer_headers, json=run_payload
    )
    assert custom_run.status_code == 200
    assert "20171" in {impact["train_code"] for impact in custom_run.json()["impacts"]}

    demote_previous_admin = auth_request(
        "PATCH",
        f"/api/v1/admin/users/{admin_id}/role",
        headers=admin_headers,
        json={"role": "viewer"},
    )
    assert demote_previous_admin.status_code == 200
    assert demote_previous_admin.json()["role"] == "viewer"
    last_admin = auth_request(
        "PATCH",
        f"/api/v1/admin/users/{viewer_id}/role",
        headers=viewer_headers,
        json={"role": "viewer"},
    )
    assert last_admin.status_code == 409

    with Session(engine) as session:
        assert session.scalar(select(User.role).where(User.id == viewer_id)) == "admin"
        assert session.scalar(select(User.role).where(User.id == admin_id)) == "viewer"


def test_public_catalog_details_and_admin_export(auth_request: Callable) -> None:
    engine = auth_request.sqlite_engine
    with Session(engine) as session:
        seed_demo_data(session)
        train_code = session.scalar(select(TrainService.code).order_by(TrainService.code))
        first_station = session.scalar(
            select(TrainStop.station_code)
            .where(TrainStop.train_service_code == train_code)
            .order_by(TrainStop.sequence)
        )
        session.add(
            User(
                email="catalog-admin@example.com",
                display_name="Catalog Admin",
                password_hash=hash_password("catalog-admin-test-password"),
                role="admin",
            )
        )
        session.commit()

    assert auth_request("GET", "/api/v1/catalog/trains").status_code == 401
    signup = auth_request(
        "POST",
        "/api/v1/auth/signup",
        json={
            "display_name": "Catalog Viewer",
            "email": "catalog-viewer@example.com",
            "password": "catalog-viewer-test-password",
        },
    )
    assert signup.status_code == 201
    viewer_token = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={
            "email": "catalog-viewer@example.com",
            "password": "catalog-viewer-test-password",
        },
    ).json()["access_token"]
    viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

    search = auth_request("GET", f"/api/v1/catalog/trains?q={train_code}", headers=viewer_headers)
    assert search.status_code == 200
    assert search.json()["total"] == 1
    assert search.json()["items"][0]["code"] == train_code

    details = auth_request("GET", f"/api/v1/catalog/trains/{train_code}", headers=viewer_headers)
    assert details.status_code == 200
    assert details.json()["code"] == train_code
    assert len(details.json()["stops"]) >= 2

    station = auth_request(
        "GET", f"/api/v1/catalog/stations/{first_station}", headers=viewer_headers
    )
    assert station.status_code == 200
    assert station.json()["service_count"] >= 1
    assert station.json()["service_offset"] == 0
    assert station.json()["service_limit"] == 12
    station_page = auth_request(
        "GET",
        f"/api/v1/catalog/stations/{first_station}?service_offset=0&service_limit=1",
        headers=viewer_headers,
    )
    assert station_page.status_code == 200
    assert station_page.json()["service_limit"] == 1
    assert len(station_page.json()["scheduled_services"]) <= 1

    forbidden_export = auth_request(
        "GET", "/api/v1/catalog/admin/exports/timetable.csv", headers=viewer_headers
    )
    assert forbidden_export.status_code == 403

    admin_token = auth_request(
        "POST",
        "/api/v1/auth/login",
        json={
            "email": "catalog-admin@example.com",
            "password": "catalog-admin-test-password",
        },
    ).json()["access_token"]
    exported = auth_request(
        "GET",
        "/api/v1/catalog/admin/exports/timetable.csv",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert exported.status_code == 200
    assert "text/csv" in exported.headers["content-type"]
    assert "train_number" in exported.text
    assert train_code in exported.text


@pytest.fixture
def auth_request(sqlite_engine, monkeypatch, unauthenticated_app):
    monkeypatch.setenv("AUTH_SECRET_KEY", "test-only-auth-secret-longer-than-32-characters")
    get_settings.cache_clear()

    def override_session():
        with Session(sqlite_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    _make_request.sqlite_engine = sqlite_engine
    yield _make_request
    app.dependency_overrides.pop(get_session, None)
    get_settings.cache_clear()
