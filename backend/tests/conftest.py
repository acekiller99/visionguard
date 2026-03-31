import uuid
from datetime import datetime, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.types import JSON

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import create_app
from app.models.models import (
    AlertLog,
    AlertRule,
    AnalyticsData,
    Camera,
    DetectionZone,
    Event,
    Heatmap,
    NotificationChannel,
    Recording,
    User,
)

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionFactory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# Map JSONB -> JSON for SQLite compatibility
@event.listens_for(engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


# Patch JSONB to JSON for SQLite
for table in Base.metadata.tables.values():
    for column in table.columns:
        if isinstance(column.type, JSONB):
            column.type = JSON()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session():
    async with TestSessionFactory() as session:
        yield session


async def override_get_db():
    async with TestSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest_asyncio.fixture
async def app():
    application = create_app()
    application.dependency_overrides[get_db] = override_get_db
    return application


@pytest_asyncio.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession):
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        hashed_password=hash_password("testpassword123"),
        full_name="Test User",
        role="admin",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def viewer_user(db_session: AsyncSession):
    user = User(
        id=uuid.uuid4(),
        email="viewer@example.com",
        hashed_password=hash_password("viewerpass123"),
        full_name="Viewer User",
        role="viewer",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def inactive_user(db_session: AsyncSession):
    user = User(
        id=uuid.uuid4(),
        email="inactive@example.com",
        hashed_password=hash_password("inactivepass1"),
        full_name="Inactive User",
        role="viewer",
        is_active=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient, test_user: User):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "testpassword123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def test_camera(db_session: AsyncSession):
    camera = Camera(
        id=uuid.uuid4(),
        name="Test Camera",
        location_description="Test Location",
        stream_url="rtsp://test:test@192.168.1.100:554/stream1",
        stream_type="rtsp",
        resolution_width=1920,
        resolution_height=1080,
        fps=30,
        process_fps=10,
        detection_model="yolo-nas-s",
        confidence_threshold=0.5,
        enabled_detections=["person", "car"],
        is_active=True,
        status="offline",
    )
    db_session.add(camera)
    await db_session.commit()
    await db_session.refresh(camera)
    return camera


@pytest_asyncio.fixture
async def test_zone(db_session: AsyncSession, test_camera: Camera):
    zone = DetectionZone(
        id=uuid.uuid4(),
        camera_id=test_camera.id,
        name="Test Zone",
        zone_type="intrusion",
        coordinates=[{"x": 0.1, "y": 0.2}, {"x": 0.5, "y": 0.2}, {"x": 0.5, "y": 0.8}, {"x": 0.1, "y": 0.8}],
        alert_enabled=True,
        target_classes=["person"],
        color="#FF0000",
        is_active=True,
    )
    db_session.add(zone)
    await db_session.commit()
    await db_session.refresh(zone)
    return zone


@pytest_asyncio.fixture
async def test_event(db_session: AsyncSession, test_camera: Camera, test_zone: DetectionZone):
    event = Event(
        id=uuid.uuid4(),
        camera_id=test_camera.id,
        zone_id=test_zone.id,
        event_type="intrusion",
        object_class="person",
        confidence=0.85,
        severity="warning",
        is_acknowledged=False,
    )
    db_session.add(event)
    await db_session.commit()
    await db_session.refresh(event)
    return event


@pytest_asyncio.fixture
async def test_alert_rule(
    db_session: AsyncSession, test_camera: Camera, test_zone: DetectionZone
):
    rule = AlertRule(
        id=uuid.uuid4(),
        name="Test Alert Rule",
        camera_id=test_camera.id,
        zone_id=test_zone.id,
        event_type="intrusion",
        severity="warning",
        cooldown_seconds=60,
        notification_channels=[],
        is_active=True,
    )
    db_session.add(rule)
    await db_session.commit()
    await db_session.refresh(rule)
    return rule


@pytest_asyncio.fixture
async def test_notification_channel(db_session: AsyncSession):
    channel = NotificationChannel(
        id=uuid.uuid4(),
        name="Test Webhook",
        channel_type="webhook",
        config={"url": "https://example.com/webhook"},
        is_active=True,
    )
    db_session.add(channel)
    await db_session.commit()
    await db_session.refresh(channel)
    return channel


@pytest_asyncio.fixture
async def test_analytics_data(db_session: AsyncSession, test_camera: Camera):
    data = AnalyticsData(
        time=datetime.now(timezone.utc),
        camera_id=test_camera.id,
        metric_type="people_count",
        value=15.0,
        metadata={},
    )
    db_session.add(data)
    await db_session.commit()
    await db_session.refresh(data)
    return data
