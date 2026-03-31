from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import Event, User
from app.schemas.schemas import EventResponse

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventResponse])
async def list_events(
    camera_id: UUID | None = None,
    zone_id: UUID | None = None,
    event_type: str | None = None,
    severity: str | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Event)

    if camera_id:
        query = query.where(Event.camera_id == camera_id)
    if zone_id:
        query = query.where(Event.zone_id == zone_id)
    if event_type:
        query = query.where(Event.event_type == event_type)
    if severity:
        query = query.where(Event.severity == severity)
    if from_date:
        query = query.where(Event.created_at >= from_date)
    if to_date:
        query = query.where(Event.created_at <= to_date)

    query = query.order_by(Event.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/summary")
async def event_summary(
    camera_id: UUID | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    from sqlalchemy import func

    query = select(Event.event_type, func.count(Event.id).label("count"))

    if camera_id:
        query = query.where(Event.camera_id == camera_id)
    if from_date:
        query = query.where(Event.created_at >= from_date)
    if to_date:
        query = query.where(Event.created_at <= to_date)

    query = query.group_by(Event.event_type)
    result = await db.execute(query)
    rows = result.all()
    return {row[0]: row[1] for row in rows}


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return event


@router.post("/{event_id}/acknowledge")
async def acknowledge_event(
    event_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    event.is_acknowledged = True
    event.acknowledged_by = current_user.id
    await db.flush()
    return {"message": "Event acknowledged"}
