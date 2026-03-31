from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import AnalyticsData, Event, User

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/people-count")
async def people_count(
    camera_id: UUID | None = None,
    zone_id: UUID | None = None,
    from_date: datetime | None = Query(default=None, alias="from"),
    to_date: datetime | None = Query(default=None, alias="to"),
    interval: str = "1h",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(AnalyticsData).where(AnalyticsData.metric_type == "people_count")

    if camera_id:
        query = query.where(AnalyticsData.camera_id == camera_id)
    if zone_id:
        query = query.where(AnalyticsData.zone_id == zone_id)
    if from_date:
        query = query.where(AnalyticsData.time >= from_date)
    if to_date:
        query = query.where(AnalyticsData.time <= to_date)

    query = query.order_by(AnalyticsData.time)
    result = await db.execute(query)
    rows = result.scalars().all()

    return [{"time": r.time.isoformat(), "value": float(r.value)} for r in rows]


@router.get("/occupancy")
async def occupancy(
    camera_id: UUID | None = None,
    zone_id: UUID | None = None,
    from_date: datetime | None = Query(default=None, alias="from"),
    to_date: datetime | None = Query(default=None, alias="to"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(AnalyticsData).where(AnalyticsData.metric_type == "occupancy")

    if camera_id:
        query = query.where(AnalyticsData.camera_id == camera_id)
    if zone_id:
        query = query.where(AnalyticsData.zone_id == zone_id)
    if from_date:
        query = query.where(AnalyticsData.time >= from_date)
    if to_date:
        query = query.where(AnalyticsData.time <= to_date)

    query = query.order_by(AnalyticsData.time)
    result = await db.execute(query)
    rows = result.scalars().all()

    return [{"time": r.time.isoformat(), "value": float(r.value)} for r in rows]


@router.get("/dashboard")
async def dashboard(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Total events today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    total_events_result = await db.execute(
        select(func.count(Event.id)).where(Event.created_at >= today_start)
    )
    total_events = total_events_result.scalar() or 0

    # Events by type
    events_by_type_result = await db.execute(
        select(Event.event_type, func.count(Event.id))
        .where(Event.created_at >= today_start)
        .group_by(Event.event_type)
    )
    events_by_type = {row[0]: row[1] for row in events_by_type_result.all()}

    # Unacknowledged events
    unack_result = await db.execute(
        select(func.count(Event.id)).where(Event.is_acknowledged == False)
    )
    unacknowledged = unack_result.scalar() or 0

    return {
        "total_events_today": total_events,
        "events_by_type": events_by_type,
        "unacknowledged_events": unacknowledged,
    }
