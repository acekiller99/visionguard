import uuid

import pytest
from httpx import AsyncClient

from app.models.models import Camera, User


class TestListCameras:
    async def test_list_cameras_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/cameras", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_cameras_with_data(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.get("/api/v1/cameras", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Camera"

    async def test_list_cameras_pagination(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.get("/api/v1/cameras?skip=0&limit=1", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) <= 1

    async def test_list_cameras_no_auth(self, client: AsyncClient):
        resp = await client.get("/api/v1/cameras")
        assert resp.status_code == 403


class TestCreateCamera:
    async def test_create_camera_success(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "New Camera",
            "stream_url": "rtsp://192.168.1.101:554/stream",
            "stream_type": "rtsp",
            "location_description": "Lobby",
        }
        resp = await client.post("/api/v1/cameras", json=payload, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "New Camera"
        assert data["stream_url"] == "rtsp://192.168.1.101:554/stream"
        assert data["stream_type"] == "rtsp"
        assert data["status"] == "offline"
        assert "id" in data

    async def test_create_camera_usb(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "USB Cam",
            "stream_url": "/dev/video0",
            "stream_type": "usb",
            "device_index": 0,
        }
        resp = await client.post("/api/v1/cameras", json=payload, headers=auth_headers)
        assert resp.status_code == 201
        assert resp.json()["device_index"] == 0

    async def test_create_camera_invalid_stream_type(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "Bad Camera",
            "stream_url": "rtsp://test",
            "stream_type": "invalid",
        }
        resp = await client.post("/api/v1/cameras", json=payload, headers=auth_headers)
        assert resp.status_code == 422

    async def test_create_camera_missing_name(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "stream_url": "rtsp://test",
            "stream_type": "rtsp",
        }
        resp = await client.post("/api/v1/cameras", json=payload, headers=auth_headers)
        assert resp.status_code == 422

    async def test_create_camera_defaults(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "Default Camera",
            "stream_url": "rtsp://test:554/stream",
            "stream_type": "rtsp",
        }
        resp = await client.post("/api/v1/cameras", json=payload, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.json()
        assert data["resolution_width"] == 1920
        assert data["resolution_height"] == 1080
        assert data["fps"] == 30
        assert data["process_fps"] == 10
        assert data["confidence_threshold"] == 0.5
        assert data["detection_model"] == "yolo-nas-s"


class TestGetCamera:
    async def test_get_camera_success(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.get(f"/api/v1/cameras/{test_camera.id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "Test Camera"

    async def test_get_camera_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.get(f"/api/v1/cameras/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestUpdateCamera:
    async def test_update_camera_success(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.put(
            f"/api/v1/cameras/{test_camera.id}",
            json={"name": "Updated Camera"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Camera"

    async def test_update_camera_partial(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.put(
            f"/api/v1/cameras/{test_camera.id}",
            json={"process_fps": 5},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["process_fps"] == 5
        assert data["name"] == "Test Camera"  # unchanged

    async def test_update_camera_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.put(
            f"/api/v1/cameras/{fake_id}",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestDeleteCamera:
    async def test_delete_camera_success(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.delete(f"/api/v1/cameras/{test_camera.id}", headers=auth_headers)
        assert resp.status_code == 204

        # Confirm it's deleted
        resp = await client.get(f"/api/v1/cameras/{test_camera.id}", headers=auth_headers)
        assert resp.status_code == 404

    async def test_delete_camera_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.delete(f"/api/v1/cameras/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestStartStopCamera:
    async def test_start_camera(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/start", headers=auth_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "Camera processing started"

    async def test_stop_camera(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.post(
            f"/api/v1/cameras/{test_camera.id}/stop", headers=auth_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "Camera processing stopped"

    async def test_start_nonexistent_camera(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.post(f"/api/v1/cameras/{fake_id}/start", headers=auth_headers)
        assert resp.status_code == 404

    async def test_stop_nonexistent_camera(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.post(f"/api/v1/cameras/{fake_id}/stop", headers=auth_headers)
        assert resp.status_code == 404


class TestCameraStats:
    async def test_get_camera_stats(
        self, client: AsyncClient, auth_headers: dict, test_camera: Camera
    ):
        resp = await client.get(
            f"/api/v1/cameras/{test_camera.id}/stats", headers=auth_headers
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["camera_id"] == str(test_camera.id)
        assert "status" in data
        assert "is_active" in data

    async def test_get_stats_nonexistent_camera(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.get(f"/api/v1/cameras/{fake_id}/stats", headers=auth_headers)
        assert resp.status_code == 404
