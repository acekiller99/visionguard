import pytest
from httpx import AsyncClient


class TestHealthCheck:
    async def test_health_check(self, client: AsyncClient):
        resp = await client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "version" in data
        assert data["version"] == "0.1.0"


class TestSystemStatus:
    async def test_system_status(self, client: AsyncClient):
        resp = await client.get("/api/v1/system/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "platform" in data
        assert "cpu_percent" in data
        assert "memory_total_gb" in data
        assert "memory_used_gb" in data
        assert "memory_percent" in data
        assert isinstance(data["cpu_percent"], (int, float))
        assert isinstance(data["memory_total_gb"], (int, float))


class TestListModels:
    async def test_list_models(self, client: AsyncClient):
        resp = await client.get("/api/v1/system/models")
        assert resp.status_code == 200
        data = resp.json()
        assert "available_models" in data
        assert "default_model" in data
        assert data["default_model"] == "yolo-nas-s"

        models = data["available_models"]
        assert len(models) >= 5
        model_names = [m["name"] for m in models]
        assert "yolo-nas-s" in model_names
        assert "yolo-nas-m" in model_names
        assert "yolo-nas-l" in model_names
        assert "yolov8n" in model_names
        assert "yolov8s" in model_names

        for model in models:
            assert "name" in model
            assert "description" in model
            assert "params" in model
            assert "license" in model
