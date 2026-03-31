from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import Camera, DetectionZone, User
from app.schemas.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

router = APIRouter(tags=["zones"])


@router.get("/cameras/{camera_id}/zones", response_model=list[ZoneResponse])
async def list_zones(
    camera_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camera not found")

    result = await db.execute(
        select(DetectionZone).where(DetectionZone.camera_id == camera_id)
    )
    return result.scalars().all()


@router.post(
    "/cameras/{camera_id}/zones",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_zone(
    camera_id: UUID,
    data: ZoneCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Camera).where(Camera.id == camera_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camera not found")

    zone_data = data.model_dump()
    zone_data["coordinates"] = [pt.model_dump() if hasattr(pt, "model_dump") else pt for pt in data.coordinates]
    zone = DetectionZone(camera_id=camera_id, **zone_data)
    db.add(zone)
    await db.flush()
    await db.refresh(zone)
    return zone


@router.get("/zones/{zone_id}", response_model=ZoneResponse)
async def get_zone(
    zone_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(DetectionZone).where(DetectionZone.id == zone_id))
    zone = result.scalar_one_or_none()
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")
    return zone


@router.put("/zones/{zone_id}", response_model=ZoneResponse)
async def update_zone(
    zone_id: UUID,
    data: ZoneUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(DetectionZone).where(DetectionZone.id == zone_id))
    zone = result.scalar_one_or_none()
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    update_data = data.model_dump(exclude_unset=True)
    if "coordinates" in update_data and update_data["coordinates"] is not None:
        update_data["coordinates"] = [
            pt.model_dump() if hasattr(pt, "model_dump") else pt for pt in data.coordinates
        ]
    for field, value in update_data.items():
        setattr(zone, field, value)

    await db.flush()
    await db.refresh(zone)
    return zone


@router.delete("/zones/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_zone(
    zone_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(DetectionZone).where(DetectionZone.id == zone_id))
    zone = result.scalar_one_or_none()
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    await db.delete(zone)
