import uuid

import pytest
from httpx import AsyncClient

from app.models.models import Camera, DetectionZone, User


class TestListZones:
    async def test_list_zones_empty(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.get(
            f"/api/v1/cameras/{test_camera.id}/zones", headers=auth_headers
        )
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_zones_with_data(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera, test_zone: DetectionZone
    ):
        resp = await client.get(
            f"/api/v1/cameras/{test_camera.id}/zones", headers=auth_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Zone"

    async def test_list_zones_camera_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.get(f"/api/v1/cameras/{fake_id}/zones", headers=auth_headers)
        assert resp.status_code == 404


class TestCreateZone:
    async def test_create_zone_polygon(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Entrance Zone",
            "zone_type": "intrusion",
            "coordinates": [
                {"x": 0.1, "y": 0.2},
                {"x": 0.5, "y": 0.2},
                {"x": 0.5, "y": 0.8},
                {"x": 0.1, "y": 0.8},
            ],
            "target_classes": ["person"],
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Entrance Zone"
        assert data["zone_type"] == "intrusion"
        assert len(data["coordinates"]) == 4
        assert data["camera_id"] == str(test_camera.id)

    async def test_create_zone_counting_line(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Entry Line",
            "zone_type": "counting_line",
            "coordinates": [{"x": 0.1, "y": 0.5}, {"x": 0.9, "y": 0.5}],
            "direction": "left_to_right",
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["zone_type"] == "counting_line"
        assert data["direction"] == "left_to_right"

    async def test_create_zone_loitering(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Loitering Zone",
            "zone_type": "loitering",
            "coordinates": [
                {"x": 0.0, "y": 0.0},
                {"x": 1.0, "y": 0.0},
                {"x": 1.0, "y": 1.0},
                {"x": 0.0, "y": 1.0},
            ],
            "loitering_threshold_seconds": 60,
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["loitering_threshold_seconds"] == 60

    async def test_create_zone_occupancy_with_max(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Occupancy Zone",
            "zone_type": "occupancy",
            "coordinates": [
                {"x": 0.2, "y": 0.2},
                {"x": 0.8, "y": 0.2},
                {"x": 0.8, "y": 0.8},
            ],
            "max_occupancy": 50,
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["max_occupancy"] == 50

    async def test_create_zone_invalid_type(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Bad Zone",
            "zone_type": "invalid_type",
            "coordinates": [{"x": 0.1, "y": 0.2}, {"x": 0.5, "y": 0.8}],
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 422

    async def test_create_zone_coordinates_out_of_range(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Bad Coords",
            "zone_type": "intrusion",
            "coordinates": [{"x": 1.5, "y": 0.2}, {"x": 0.5, "y": 0.8}],
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 422

    async def test_create_zone_too_few_coordinates(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        payload = {
            "name": "Bad Coords",
            "zone_type": "intrusion",
            "coordinates": [{"x": 0.1, "y": 0.2}],
        }
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 422

    async def test_create_zone_camera_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        payload = {
            "name": "Orphan Zone",
            "zone_type": "intrusion",
            "coordinates": [{"x": 0.1, "y": 0.2}, {"x": 0.5, "y": 0.8}],
        }
        resp = await client.post(
            f"/api/v1/cameras/{fake_id}/zones",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestGetZone:
    async def test_get_zone_success(
        self, client: AsyncClient, auth_headers: dict, test_zone: DetectionZone
    ):
        resp = await client.get(f"/api/v1/zones/{test_zone.id}", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Test Zone"
        assert data["zone_type"] == "intrusion"

    async def test_get_zone_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.get(f"/api/v1/zones/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestUpdateZone:
    async def test_update_zone_name(
        self, client: AsyncClient, auth_headers: dict, test_zone: DetectionZone
    ):
        resp = await client.put(
            f"/api/v1/zones/{test_zone.id}",
            json={"name": "Updated Zone"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Zone"

    async def test_update_zone_color(
        self, client: AsyncClient, auth_headers: dict, test_zone: DetectionZone
    ):
        resp = await client.put(
            f"/api/v1/zones/{test_zone.id}",
            json={"color": "#00FF00"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["color"] == "#00FF00"

    async def test_update_zone_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.put(
            f"/api/v1/zones/{fake_id}",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestDeleteZone:
    async def test_delete_zone_success(
        self, client: AsyncClient, auth_headers: dict, test_zone: DetectionZone
    ):
        resp = await client.delete(f"/api/v1/zones/{test_zone.id}", headers=auth_headers)
        assert resp.status_code == 204

        resp = await client.get(f"/api/v1/zones/{test_zone.id}", headers=auth_headers)
        assert resp.status_code == 404

    async def test_delete_zone_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.delete(f"/api/v1/zones/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404
