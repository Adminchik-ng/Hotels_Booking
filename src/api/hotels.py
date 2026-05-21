from datetime import date

from fastapi import Query, APIRouter, Body
from fastapi_cache.decorator import cache

from src.api.dependencies import PaginationDep, DBDep
from src.exception import (
    HotelNotFoundHTTPException,
)
from src.schemas.hotels import HotelPATCH, HotelAdd
from src.services.hotels import HotelService

router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get("")
@cache(expire=10)
async def get_hotels(
    pagination: PaginationDep,
    db: DBDep,
    date_from: date = Query(example="2026-02-03"),
    date_to: date = Query(example="2026-02-03"),
    location: str | None = Query(None, description="Локация отеля"),
    title: str | None = Query(None, description="Название отеля"),
):
    await HotelService(db).get_hotels(
        pagination=pagination,
        date_from=date_from,
        date_to=date_to,
        location=location,
        title=title,
    )


@router.get("/{hotel_id}")
async def get_hotel_id(hotel_id: int, db: DBDep):
    res = HotelService(db).get_hotel_id(hotel_id=hotel_id)
    if res is None:
        raise HotelNotFoundHTTPException


@router.delete("/{hotel_id}")
async def delete_hotel(hotel_id: int, db: DBDep):
    await HotelService(db).delete_hotel(hotel_id=hotel_id)
    return {"status": "ok"}


@router.post("")
async def create_hotel(
    db: DBDep,
    hotel_data: HotelAdd = Body(
        openapi_examples={
            "sochi_example": {
                "summary": "Отель в Сочи",
                "value": {
                    "title": "Sochi resort elite",
                    "location": "Сочи, ул. Моря, 5",
                },
            },
            "another_example": {
                "summary": "Отель в Москве",
                "value": {"title": "Отель Русь", "location": "Москва, ул. Пушкина, 7"},
            },
        }
    ),
):
    hotel = await HotelService(db).create_hotel(hotel_data=hotel_data)
    return {"status": "ok", "data": hotel}


@router.put("/{hotel_id}")
async def update_hotel(db: DBDep, hotel_id: int, hotel_data: HotelAdd):
    await HotelService(db).update_hotel(hotel_id=hotel_id, hotel_data=hotel_data)
    return {"status": "ok"}


@router.patch(
    "/{hotel_id}",
    summary="Частично обновить данные об отеле",
    description="**Данная** ручка частично меняет данные об отеле",
)
async def patch_hotel(db: DBDep, hotel_id: int, hotel_data: HotelPATCH):
    await HotelService(db).patch_hotel(hotel_id=hotel_id, hotel_data=hotel_data)
    return {"status": "ok"}
