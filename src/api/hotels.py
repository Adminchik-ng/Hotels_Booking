import logging
import time
from datetime import date

from fastapi import Query, APIRouter, Body
from fastapi_cache.decorator import cache

from src.api.dependencies import PaginationDep, HotelServiceDep
from src.schemas.auth import StatusResponse
from src.schemas.hotels import HotelPATCH, HotelAdd, Hotel

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get("", response_model=list[Hotel])
@cache(expire=10)
async def get_hotels(
        pagination: PaginationDep,
        hotel_service: HotelServiceDep,
        date_from: date = Query(example="2026-02-03"),
        date_to: date = Query(example="2026-02-03"),
        location: str | None = Query(None, description="Локация отеля"),
        title: str | None = Query(None, description="Название отеля"),
):
    logger.info("Getting hotels from %s to %s", date_from, date_to)
    start_time = time.perf_counter()
    res = await hotel_service.get_hotels(
        page=pagination.page,
        per_page=pagination.per_page,
        date_from=date_from,
        date_to=date_to,
        location=location,
        title=title,
    )
    duration = time.perf_counter() - start_time
    logger.info(f"Successfully got hotels from {date_from} to {date_to} in {duration:.3f} seconds")
    return res


@router.get("/{hotel_id}", response_model=Hotel)
async def get_hotel_id(hotel_id: int, hotel_service: HotelServiceDep):
    logger.info("Getting hotel by id %s", hotel_id)
    res = await hotel_service.get_hotel_id(hotel_id=hotel_id)
    logger.info("Successfully got hotel by id %s", hotel_id)
    return res


@router.delete("/{hotel_id}", response_model=StatusResponse)
async def delete_hotel(hotel_id: int, hotel_service: HotelServiceDep):
    logger.warning("Deleting hotel by id %s", hotel_id)
    await hotel_service.delete_hotel(hotel_id=hotel_id)
    logger.info("Successfully deleted hotel by id %s", hotel_id)
    return StatusResponse(status="ok")


@router.post("", response_model=Hotel)
async def create_hotel(
        hotel_service: HotelServiceDep,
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
    logger.info("Creating hotel by data: title=%s, location=%s", hotel_data.title, hotel_data.location)
    res = await hotel_service.create_hotel(hotel_data=hotel_data)
    logger.info("Successfully created hotel by data: title=%s, location=%s", hotel_data.title, hotel_data.location)
    return res


@router.put("/{hotel_id}", response_model=Hotel)
async def update_hotel(hotel_service: HotelServiceDep, hotel_id: int, hotel_data: HotelAdd):
    logger.info("Updating hotel by id %s, params: title=%s, location=%s", hotel_id, hotel_data.title,
                hotel_data.location)
    res = await hotel_service.update_hotel(hotel_id=hotel_id, hotel_data=hotel_data)
    logger.info(
        "Successfully updated hotel by id %s, params: title=%s, location=%s", hotel_id, hotel_data.title,
        hotel_data.location)
    return res


@router.patch(
    "/{hotel_id}",
    summary="Частично обновить данные об отеле",
    description="**Данная** ручка частично меняет данные об отеле",
    response_model=Hotel,
)
async def patch_hotel(hotel_service: HotelServiceDep, hotel_id: int, hotel_data: HotelPATCH):
    logger.info(
        "Partly updating hotel by id %s, params: title=%s, location=%s", hotel_id, hotel_data.title,
        hotel_data.location)
    res = await hotel_service.patch_hotel(hotel_id=hotel_id, hotel_data=hotel_data)
    logger.info(
        "Successfully partly updated hotel by id %s, params: title=%s, location=%s", hotel_id,
        hotel_data.title,
        hotel_data.location)
    return res
