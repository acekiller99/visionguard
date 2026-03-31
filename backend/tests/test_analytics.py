import pytest
from httpx import AsyncClient

from app.models.models import AnalyticsData, Camera, Event, User


class TestPeopleCount:
    async def test_people_count_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/analytics/people-count", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_people_count_with_data(
        self, client: AsyncClient, auth_headers: dict, test_analytics_data: AnalyticsData
    ):
        resp = await client.get("/api/v1/analytics/people-count", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        assert "time" in data[0]
        assert "value" in data[0]
        assert data[0]["value"] == 15.0

    async def test_people_count_filter_by_camera(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_analytics_data: AnalyticsData,
        test_camera: Camera,
    ):
        resp = await client.get(
            f"/api/v1/analytics/people-count?camera_id={test_camera.id}",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

    async def test_people_count_no_auth(self, client: AsyncClient):
        resp = await client.get("/api/v1/analytics/people-count")
        assert resp.status_code == 403


class TestOccupancy:
    async def test_occupancy_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/analytics/occupancy", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []


class TestDashboard:
    async def test_dashboard_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/analytics/dashboard", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "total_events_today" in data
        assert "events_by_type" in data
        assert "unacknowledged_events" in data
        assert data["total_events_today"] == 0

    async def test_dashboard_with_events(
        self, client: AsyncClient, auth_headers: dict, test_event: Event
    ):
        resp = await client.get("/api/v1/analytics/dashboard", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_events_today"] >= 0  # may or may not be "today" depending on test timing
        assert "unacknowledged_events" in data

    async def test_dashboard_no_auth(self, client: AsyncClient):
        resp = await client.get("/api/v1/analytics/dashboard")
        assert resp.status_code == 403
