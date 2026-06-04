import logging

from pydantic import BaseModel
from sqlalchemy import select, insert, delete, update
from sqlalchemy.exc import NoResultFound

from src.exception import ObjectNotFoundException
from src.repositories.mappers.base import DataMapper

logger = logging.getLogger(__name__)


class BaseRepository:
    model = None
    mapper: DataMapper = None

    def __init__(self, session):
        self.session = session

    async def get_filtered(self, *filter, **filter_by):
        logger.debug('BaseRepository.get_filtered called')
        query = select(self.model).filter(*filter).filter_by(**filter_by)
        result = await self.session.execute(query)
        res = [
            self.mapper.map_to_domain_entity(item) for item in result.scalars().all()
        ]
        logger.info('BaseRepository: Successfully got filtered %s results', len(res))
        return res

    async def get_all(self, *args, **kwargs):
        logger.debug('BaseRepository.get_all called')
        res = await self.get_filtered()
        logger.info('BaseRepository: Successfully got all %s results', len(res))
        return res

    async def get_one_or_none(self, **filter_by):
        logger.debug('BaseRepository.get_one_or_none called')
        query = select(self.model).filter_by(**filter_by)
        result = await self.session.execute(query)
        item = result.scalars().one_or_none()
        if item is None:
            return None
        return self.mapper.map_to_domain_entity(item)

    async def get_one(self, **filter_by):
        logger.debug('BaseRepository.get_one called')
        query = select(self.model).filter_by(**filter_by)
        result = await self.session.execute(query)
        try:
            item = result.scalar_one()
        except NoResultFound:
            logger.warning('BaseRepository: Object not found')
            raise ObjectNotFoundException
        return self.mapper.map_to_domain_entity(item)

    async def add(self, add_data: BaseModel):
        logger.debug('BaseRepository.add called')
        add_data_stmt = (
            insert(self.model).values(**add_data.model_dump()).returning(self.model)
        )
        result = await self.session.execute(add_data_stmt)
        item = result.scalars().one()
        return self.mapper.map_to_domain_entity(item)

    async def add_bulk(self, add_data: list[BaseModel]):
        logger.debug('BaseRepository.add_bulk called')
        add_data_stmt = insert(self.model).values(
            [item.model_dump() for item in add_data]
        )
        await self.session.execute(add_data_stmt)

    async def edit(
            self, update_data: BaseModel, exclude_unset: bool = False, **filter_by
    ):
        logger.debug('BaseRepository.edit called')
        edit_hotel_stmt = (
            update(self.model)
            .filter_by(**filter_by)
            .values(**update_data.model_dump(exclude_unset=exclude_unset))
            .returning(self.model)
        )
        result = await self.session.execute(edit_hotel_stmt)
        item = result.scalars().one()
        return self.mapper.map_to_domain_entity(item)

    async def delete(self, **filter_by):
        logger.warning('BaseRepository.delete called')
        delete_stmt = delete(self.model).filter_by(**filter_by).returning(self.model)
        await self.session.execute(delete_stmt)
        logger.info('BaseRepository: Successfully deleted',)
