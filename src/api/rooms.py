from datetime import date

from fastapi import APIRouter, Query

from src.api.dependencies import DBDep
from src.exception import (
    RoomNotFoundHTTPException,
    RoomNotFoundException,
)
from src.schemas.rooms import RoomRequest, RoomPatchRequest
from src.services.rooms import RoomService

router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/rooms")
async def get_rooms(
    db: DBDep,
    hotel_id: int,
    date_from: date = Query(example="2026-02-03"),
    date_to: date = Query(example="2026-02-03"),
):
    return await RoomService(db).get_rooms(
        hotel_id=hotel_id, date_from=date_from, date_to=date_to
    )


@router.post("/{hotel_id}/create_room")
async def create_room(db: DBDep, hotel_id: int, room_data: RoomRequest):
    try:
        room = await RoomService(db).create_room(hotel_id=hotel_id, room_data=room_data)
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException

    return {"status": "ok", "data": room}


@router.get("/{hotel_id}/rooms/{room_id}")
async def get_room_id(db: DBDep, hotel_id: int, room_id: int):
    return RoomService(db).get_room_id(hotel_id=hotel_id, room_id=room_id)


@router.delete("/{hotel_id}/rooms/{room_id}")
async def delete_room(db: DBDep, hotel_id: int, room_id: int):
    await RoomService(db).delete_room(hotel_id=hotel_id, room_id=room_id)
    return {"status": "ok"}


@router.put("/{hotel_id}/rooms/{room_id}")
async def update_room(db: DBDep, hotel_id: int, room_id: int, room_data: RoomRequest):
    await RoomService(db).update_room(
        hotel_id=hotel_id, room_id=room_id, room_data=room_data
    )
    return {"status": "ok"}


@router.patch(
    "/{hotel_id}/rooms/{room_id}",
    summary="Частично обновить данные о комнате",
    description="**Данная** ручка частично меняет данные о комнате",
)
async def patch_hotel(
    db: DBDep, hotel_id: int, room_id: int, room_data: RoomPatchRequest
):
    await RoomService(db).patch_hotel(
        hotel_id=hotel_id, room_id=room_id, room_data=room_data
    )
    return {"status": "ok"}
