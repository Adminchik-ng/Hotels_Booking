import logging
from datetime import date

from sqlalchemy import select

from src.exception import AllRoomsAreBookedException
from src.models.bookings import BookingsOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import BookingDataMapper
from src.repositories.utils import rooms_id_from_booking
from src.schemas.bookings import BookingAdd

logger = logging.getLogger(__name__)


class BookingsRepository(BaseRepository):
    model = BookingsOrm
    mapper = BookingDataMapper

    async def get_bookings_with_today_checkin(self):
        logger.debug("BookingsRepository.get_bookings_with_today_checkin called")
        query = select(BookingsOrm).filter(BookingsOrm.date_from == date.today())
        res = await self.session.execute(query)
        return [
            self.mapper.map_to_domain_entity(booking) for booking in res.scalars().all()
        ]

    async def add_booking(self, data: BookingAdd, hotel_id: int):
        logger.debug("BookingRepository.add_booking called")
        rooms_result = await self.session.execute(
            rooms_id_from_booking(
                date_from=data.date_from, date_to=data.date_to, hotel_id=hotel_id
            )
        )
        available_room_ids: list[int] = rooms_result.scalars().all()

        if data.room_id in available_room_ids:
            return await self.add(data)

        logger.warning("BookingRepository: All rooms are booked")
        raise AllRoomsAreBookedException
