from src.api.dependencies import UserIdDep
from src.exception import (
    ObjectNotFoundException,
    AllRoomsAreBookedException,
    RoomNotFoundException,
)
from src.schemas.bookings import BookingRequest, BookingAdd
from src.services.base import BaseService


class BookingService(BaseService):
    async def get_all_bookings(self):
        return await self.db.bookings.get_all()

    async def get_me(self, user_id: UserIdDep):
        return await self.db.bookings.get_filtered(user_id=user_id)

    async def add_booking(self, user_id: UserIdDep, booking_data: BookingRequest):
        try:
            room = await self.db.rooms.get_one_with_rels(id=booking_data.room_id)
        except ObjectNotFoundException as e:
            raise RoomNotFoundException from e
        price = room.price
        booking_data = BookingAdd(
            **booking_data.model_dump(), user_id=user_id, price=price
        )
        try:
            result = await self.db.bookings.add_booking(booking_data, room.hotel_id)
        except AllRoomsAreBookedException as e:
            raise AllRoomsAreBookedException from e
        await self.db.commit()
        return result
