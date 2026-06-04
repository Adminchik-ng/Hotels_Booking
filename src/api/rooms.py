import logging
import time
from datetime import date

from fastapi import APIRouter, Query

from src.api.dependencies import RoomServiceDep
from src.schemas.auth import StatusResponse
from src.schemas.rooms import RoomRequest, RoomPatchRequest, RoomWithRels

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/rooms", response_model=list[RoomWithRels])
async def get_rooms(
        room_service: RoomServiceDep,
        hotel_id: int,
        date_from: date = Query(example="2026-02-03"),
        date_to: date = Query(example="2026-02-03"),
):
    logger.info('Getting rooms for hotel_id=%s, date from %s to %s', hotel_id, date_from, date_to)
    start_time = time.perf_counter()
    res = await room_service.get_rooms(
        hotel_id=hotel_id, date_from=date_from, date_to=date_to
    )
    duration = time.perf_counter() - start_time
    logger.info(
        f'Successfully got rooms for hotel_id={hotel_id}, date from {date_from} to {date_to} in {duration:3f} seconds')
    return res


@router.post("/{hotel_id}/create_room", response_model=RoomWithRels)
async def create_room(room_service: RoomServiceDep, hotel_id: int, room_data: RoomRequest):
    logger.info(
        'Creating room for hotel_id=%s: title=%s, price=%s, quantity=%s', hotel_id, room_data.title,
        room_data.price,
        room_data.quantity)
    res = await room_service.create_room(hotel_id=hotel_id, room_data=room_data)
    logger.info(
        'Successfully created room for hotel_id=%s: title=%s, price=%s, quantity=%s', hotel_id,
        room_data.title,
        room_data.price,
        room_data.quantity)
    return res


@router.get("/{hotel_id}/rooms/{room_id}", response_model=RoomWithRels)
async def get_room_id(room_service: RoomServiceDep, hotel_id: int, room_id: int):
    logger.info('Getting room: id=%s, hotel_id=%s', room_id, hotel_id)
    res = await room_service.get_room_id(hotel_id=hotel_id, room_id=room_id)
    logger.info('Successfully got room: id=%s, hotel_id=%s', room_id, hotel_id)
    return res


@router.delete("/{hotel_id}/rooms/{room_id}", response_model=StatusResponse)
async def delete_room(room_service: RoomServiceDep, hotel_id: int, room_id: int):
    logger.warning('Deleting room: id=%s, hotel_id=%s', room_id, hotel_id)
    await room_service.delete_room(hotel_id=hotel_id, room_id=room_id)
    logger.info('Successfully deleted room: id=%s, hotel_id=%s', room_id, hotel_id)
    return StatusResponse(status="ok")


@router.put("/{hotel_id}/rooms/{room_id}", response_model=RoomWithRels)
async def update_room(room_service: RoomServiceDep, hotel_id: int, room_id: int, room_data: RoomRequest):
    logger.info(
        'Updating room_id=%s for hotel_id=%s: title=%s, price=%s, quantity=%s', room_id, hotel_id,
        room_data.title,
        room_data.price,
        room_data.quantity)
    res = await room_service.update_room(
        hotel_id=hotel_id, room_id=room_id, room_data=room_data
    )
    logger.info(
        'Successfully updated room_id=%s for hotel_id=%s: title=%s, price=%s, quantity=%s', room_id, hotel_id,
        room_data.title,
        room_data.price, room_data.quantity)
    return res


@router.patch(
    "/{hotel_id}/rooms/{room_id}",
    summary="Частично обновить данные о комнате",
    description="**Данная** ручка частично меняет данные о комнате",
    response_model=RoomWithRels,
)
async def patch_hotel(
        room_service: RoomServiceDep, hotel_id: int, room_id: int, room_data: RoomPatchRequest
):
    logger.info(
        'Partly updating room_id=%s for hotel_id=%s: title=%s, price=%s, quantity=%s', room_id, hotel_id,
        room_data.title,
        room_data.price, room_data.quantity)
    res = await room_service.patch_hotel(
        hotel_id=hotel_id, room_id=room_id, room_data=room_data
    )
    logger.info(
        'Successfully partly updated room_id=%s for hotel_id=%s: title=%s, price=%s, quantity=%s', room_id,
        hotel_id,
        room_data.title,
        room_data.price, room_data.quantity)
    return res
