import logging

from src.exception import (
    ObjectNotFoundException,
    AllRoomsAreBookedException,
    RoomNotFoundException,
)
from src.repositories.bookings import BookingsRepository
from src.repositories.rooms import RoomsRepository
from src.schemas.bookings import BookingRequest, BookingAdd
from src.services.base import BaseService

logger = logging.getLogger(__name__)


class BookingService(BaseService):
    def __init__(
            self,
            bookings_repo: BookingsRepository,
            rooms_repo: RoomsRepository,
    ):
        self.bookings = bookings_repo
        self.rooms = rooms_repo

    async def get_all_bookings(self):
        logger.debug("BookingService.get_all_bookings called")
        res = await self.bookings.get_all()
        logger.info('BookingService: Successfully got all bookings')
        return res

    async def get_me(self, user_id: int):
        logger.debug("BookingService.get_me called with user_id=%s", user_id)
        res = await self.bookings.get_filtered(user_id=user_id)
        logger.info("BookingService: Successfully got bookings for user_id=%s", user_id)
        return res

    async def add_booking(self, user_id: int, booking_data: BookingRequest):
        logger.debug("BookingService.add_booking called")
        try:
            logger.info('BookingService.add_booking: Getting room with id=%s for booking', booking_data.room_id)
            room = await self.rooms.get_one_with_rels(id=booking_data.room_id)
        except ObjectNotFoundException as e:
            logger.warning('BookingService: Room with id=%s not found', booking_data.room_id)
            raise RoomNotFoundException from e
        price = room.price
        booking_data = BookingAdd(
            **booking_data.model_dump(), user_id=user_id, price=price
        )
        try:
            logger.info('BookingService: Adding booking in room with id=%s', booking_data.room_id)
            result = await self.bookings.add_booking(booking_data, room.hotel_id)
        except AllRoomsAreBookedException as e:
            logger.warning('BookingService: Room with id=%s is booked', booking_data.room_id)
            raise AllRoomsAreBookedException from e
        logger.info('BookingService: Successfully added booking in room with id=%s', booking_data.room_id)
        return result
