import logging
from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm import selectinload

from src.exception import RoomNotFoundException
from src.models.rooms import RoomsOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import RoomDataWithRelsMapper
from src.repositories.utils import rooms_id_from_booking

logger = logging.getLogger(__name__)


class RoomsRepository(BaseRepository):
    model = RoomsOrm
    mapper = RoomDataWithRelsMapper

    async def get_filtered_by_time(self, hotel_id, date_from: date, date_to: date):
        logger.debug('RoomsRepository.get_filtered_by_time called')

        rooms_ids_to_get = rooms_id_from_booking(date_from, date_to, hotel_id)

        # print(query.compile(bind=engine, compile_kwargs={"literal_binds": True }))

        query = (
            select(self.model)
            .options(selectinload(self.model.facilities))
            .filter(RoomsOrm.id.in_(rooms_ids_to_get))
        )
        result = await self.session.execute(query)
        items = result.scalars().all()
        return [self.mapper.map_to_domain_entity(item) for item in items]

    async def get_one_with_rels(self, **filter_by):
        logger.debug('RoomsRepository.get_one_with_rels called')
        query = (
            select(self.model)
            .options(selectinload(self.model.facilities))
            .filter_by(**filter_by)
        )
        result = await self.session.execute(query)
        try:
            item = result.scalar_one()
        except NoResultFound:
            logger.warning('RoomsRepository: Room not found')
            raise RoomNotFoundException
        return self.mapper.map_to_domain_entity(item)
