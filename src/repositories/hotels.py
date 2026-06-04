import logging
from datetime import date

from sqlalchemy import select

from src.models.hotels import HotelsOrm
from src.models.rooms import RoomsOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import HotelDataMapper
from src.repositories.utils import rooms_id_from_booking
from src.schemas.hotels import Hotel

logger = logging.getLogger(__name__)


class HotelsRepository(BaseRepository):
    model = HotelsOrm
    mapper = HotelDataMapper

    async def get_filtered_by_time(
            self, location, title, limit, offset, date_from: date, date_to: date
    ) -> list[Hotel]:
        logger.debug('HotelsRepository.get_filtered_by_time called')
        rooms_id_to_get = rooms_id_from_booking(date_from=date_from, date_to=date_to)
        hotels_ids = (
            select(RoomsOrm.hotel_id)
            .select_from(RoomsOrm)
            .filter(RoomsOrm.id.in_(rooms_id_to_get))
        )
        result_hotels_id = (
            select(HotelsOrm.id)
            .select_from(HotelsOrm)
            .filter(HotelsOrm.id.in_(hotels_ids))
        )
        if location:
            result_hotels_id = result_hotels_id.where(
                HotelsOrm.location.ilike(f"%{location.strip()}%")
            )
        if title:
            result_hotels_id = result_hotels_id.where(
                HotelsOrm.title.ilike(f"%{title.strip()}%")
            )
        result_hotels_id = result_hotels_id.limit(limit).offset(offset)
        return await self.get_filtered(HotelsOrm.id.in_(result_hotels_id))
