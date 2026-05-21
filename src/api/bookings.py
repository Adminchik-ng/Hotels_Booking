from fastapi import APIRouter

from src.api.dependencies import DBDep, UserIdDep
from src.exception import (
    AllRoomsAreBookedException,
    AllRoomsAreBookedHTTPException,
    RoomNotFoundException,
    RoomNotFoundHTTPException,
)
from src.schemas.bookings import BookingRequest
from src.services.bookings import BookingService

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.get("")
async def get_all_bookings(db: DBDep):
    return await BookingService(db).get_all_bookings()


@router.get("/me")
async def get_me(user_id: UserIdDep, db: DBDep):
    return await BookingService(db).get_me(user_id=user_id)


@router.post("")
async def add_booking(user_id: UserIdDep, db: DBDep, booking_data: BookingRequest):
    try:
        result = await BookingService(db).add_booking(
            user_id=user_id, booking_data=booking_data
        )
        return {"status": "ok", "result": result}
    except AllRoomsAreBookedException as e:
        raise AllRoomsAreBookedHTTPException from e
    except RoomNotFoundException as e:
        raise RoomNotFoundHTTPException from e
