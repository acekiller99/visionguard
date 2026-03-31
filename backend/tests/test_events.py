import uuid

import pytest
from httpx import AsyncClient

from app.models.models import Camera, DetectionZone, Event, User


class TestListEvents:
    async def test_list_events_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/events", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_events_with_data(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get("/api/v1/events", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["event_type"] == "intrusion"
        assert data[0]["severity"] == "warning"

    async def test_list_events_filter_by_camera(
        self, client: AsyncClient, auth_headers: dict, test_event: Event, test_camera: Camera
    ):
        resp = await client.get(
            f"/api/v1/events?camera_id={test_camera.id}", headers=auth_headers
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    async def test_list_events_filter_by_type(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get(
            "/api/v1/events?event_type=intrusion", headers=auth_headers
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    async def test_list_events_filter_by_severity(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get(
            "/api/v1/events?severity=warning", headers=auth_headers
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    async def test_list_events_filter_no_match(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get(
            "/api/v1/events?event_type=nonexistent", headers=auth_headers
        )
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_events_pagination(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get(
            "/api/v1/events?skip=0&limit=1", headers=auth_headers
        )
        assert resp.status_code == 200
        assert len(resp.json()) <= 1

    async def test_list_events_no_auth(self, client: AsyncClient):
        resp = await client.get("/api/v1/events")
        assert resp.status_code == 403


class TestGetEvent:
    async def test_get_event_success(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get(f"/api/v1/events/{test_event.id}", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["event_type"] == "intrusion"
        assert data["object_class"] == "person"
        assert data["is_acknowledged"] is False

    async def test_get_event_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.get(f"/api/v1/events/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestEventSummary:
    async def test_event_summary_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/events/summary", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == {}

    async def test_event_summary_with_data(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get("/api/v1/events/summary", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "intrusion" in data
        assert data["intrusion"] == 1


class TestAcknowledgeEvent:
    async def test_acknowledge_event_success(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.post(
            f"/api/v1/events/{test_event.id}/acknowledge", headers=auth_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "Event acknowledged"

        # Verify event is now acknowledged
        resp = await client.get(f"/api/v1/events/{test_event.id}", headers=auth_headers)
        assert resp.json()["is_acknowledged"] is True

    async def test_acknowledge_nonexistent_event(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.post(
            f"/api/v1/events/{fake_id}/acknowledge", headers=auth_headers
        )
        assert resp.status_code == 404
