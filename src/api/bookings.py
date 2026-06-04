import logging
import time

from fastapi import APIRouter

from src.api.dependencies import UserIdDep, BookingServiceDep
from src.schemas.bookings import BookingRequest, Booking

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.get("", response_model=list[Booking])
async def get_all_bookings(booking_service: BookingServiceDep):
    logger.info("Getting all bookings")
    start_time = time.perf_counter()
    res = await booking_service.get_all_bookings()
    duration = time.perf_counter() - start_time
    logger.info(f"Got all bookings in {duration:.3f}s")
    return res


@router.get("/me", response_model=list[Booking])
async def get_me(user_id: UserIdDep, booking_service: BookingServiceDep):
    logger.info("Getting me for user %s", user_id)
    res = await booking_service.get_me(user_id=user_id)
    logger.info("Successfully got me for user %s", user_id)
    return res


@router.post("", response_model=Booking)
async def add_booking(user_id: UserIdDep, booking_service: BookingServiceDep, booking_data: BookingRequest):
    logger.info(
        "Adding booking for user %s: room_id:%s, date_from:%s, date_to:%s", user_id, booking_data.room_id,
        booking_data.date_from, booking_data.date_to)
    res = await booking_service.add_booking(
        user_id=user_id, booking_data=booking_data
    )
    logger.info(
        "Successfully added booking for user %s: room_id:%s, date_from:%s, date_to:%s", user_id, booking_data.room_id,
        booking_data.date_from, booking_data.date_to)
    return res
