import uuid

import pytest
from httpx import AsyncClient

from app.models.models import (
    AlertLog,
    AlertRule,
    Camera,
    DetectionZone,
    NotificationChannel,
    User,
)


class TestListAlertRules:
    async def test_list_rules_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/alerts/rules", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_rules_with_data(
        self, client: AsyncClient, auth_headers: dict, test_alert_rule: AlertRule
    ):
        resp = await client.get("/api/v1/alerts/rules", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Alert Rule"


class TestCreateAlertRule:
    async def test_create_rule_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_camera: Camera,
        test_zone: DetectionZone,
    ):
        payload = {
            "name": "Intrusion Alert",
            "camera_id": str(test_camera.id),
            "zone_id": str(test_zone.id),
            "event_type": "intrusion",
            "severity": "critical",
            "cooldown_seconds": 120,
        }
        resp = await client.post("/api/v1/alerts/rules", json=payload, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Intrusion Alert"
        assert data["severity"] == "critical"
        assert data["cooldown_seconds"] == 120

    async def test_create_rule_with_schedule(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_camera: Camera,
        test_zone: DetectionZone,
    ):
        payload = {
            "name": "After Hours Alert",
            "camera_id": str(test_camera.id),
            "zone_id": str(test_zone.id),
            "event_type": "intrusion",
            "schedule": {"days": [0, 1, 2, 3, 4], "start_time": "18:00", "end_time": "06:00"},
        }
        resp = await client.post("/api/v1/alerts/rules", json=payload, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.json()
        assert data["schedule"] is not None
        assert data["schedule"]["start_time"] == "18:00"

    async def test_create_rule_invalid_severity(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_camera: Camera,
        test_zone: DetectionZone,
    ):
        payload = {
            "name": "Bad Rule",
            "camera_id": str(test_camera.id),
            "zone_id": str(test_zone.id),
            "event_type": "intrusion",
            "severity": "invalid",
        }
        resp = await client.post("/api/v1/alerts/rules", json=payload, headers=auth_headers)
        assert resp.status_code == 422


class TestUpdateAlertRule:
    async def test_update_rule_success(
        self, client: AsyncClient, auth_headers: dict, test_alert_rule: AlertRule
    ):
        resp = await client.put(
            f"/api/v1/alerts/rules/{test_alert_rule.id}",
            json={"name": "Updated Rule", "severity": "critical"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Updated Rule"
        assert data["severity"] == "critical"

    async def test_update_rule_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.put(
            f"/api/v1/alerts/rules/{fake_id}",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert resp.status_code == 404


class TestDeleteAlertRule:
    async def test_delete_rule_success(
        self, client: AsyncClient, auth_headers: dict, test_alert_rule: AlertRule
    ):
        resp = await client.delete(
            f"/api/v1/alerts/rules/{test_alert_rule.id}", headers=auth_headers
        )
        assert resp.status_code == 204

    async def test_delete_rule_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        resp = await client.delete(f"/api/v1/alerts/rules/{fake_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestAlertLog:
    async def test_list_alert_logs_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/alerts/log", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []


class TestNotificationChannels:
    async def test_list_channels_empty(self, client: AsyncClient, auth_headers: dict):
        resp = await client.get("/api/v1/notifications/channels", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_channels_with_data(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_notification_channel: NotificationChannel,
    ):
        resp = await client.get("/api/v1/notifications/channels", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test Webhook"
        assert data[0]["channel_type"] == "webhook"

    async def test_create_channel_webhook(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "My Webhook",
            "channel_type": "webhook",
            "config": {"url": "https://hooks.example.com/notify"},
        }
        resp = await client.post(
            "/api/v1/notifications/channels", json=payload, headers=auth_headers
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "My Webhook"
        assert data["channel_type"] == "webhook"

    async def test_create_channel_telegram(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "Telegram Channel",
            "channel_type": "telegram",
            "config": {"bot_token": "123:ABC", "chat_id": "-100123456"},
        }
        resp = await client.post(
            "/api/v1/notifications/channels", json=payload, headers=auth_headers
        )
        assert resp.status_code == 201
        assert resp.json()["channel_type"] == "telegram"

    async def test_create_channel_invalid_type(self, client: AsyncClient, auth_headers: dict):
        payload = {
            "name": "Bad Channel",
            "channel_type": "sms",
            "config": {},
        }
        resp = await client.post(
            "/api/v1/notifications/channels", json=payload, headers=auth_headers
        )
        assert resp.status_code == 422

    async def test_update_channel_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_notification_channel: NotificationChannel,
    ):
        payload = {
            "name": "Updated Webhook",
            "channel_type": "webhook",
            "config": {"url": "https://new-hook.example.com"},
        }
        resp = await client.put(
            f"/api/v1/notifications/channels/{test_notification_channel.id}",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Webhook"

    async def test_update_channel_not_found(self, client: AsyncClient, auth_headers: dict):
        fake_id = uuid.uuid4()
        payload = {
            "name": "Updated",
            "channel_type": "webhook",
            "config": {"url": "https://test.com"},
        }
        resp = await client.put(
            f"/api/v1/notifications/channels/{fake_id}",
            json=payload,
            headers=auth_headers,
        )
        assert resp.status_code == 404
