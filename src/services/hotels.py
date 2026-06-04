import logging
from datetime import date

from src.exception import (
    check_date_from_is_after_than_date_to,
    HotelNotFoundException, )
from src.repositories.hotels import HotelsRepository
from src.schemas.hotels import HotelAdd, HotelPATCH
from src.services.base import BaseService

logger = logging.getLogger(__name__)


class HotelService(BaseService):
    def __init__(
            self,
            hotels_repo: HotelsRepository,
    ):
        self.hotels = hotels_repo

    async def get_hotels(
            self,
            page: int,
            per_page: int,
            date_from: date,
            date_to: date,
            location: str | None,
            title: str | None,
    ):
        logger.debug('HotelService.get_hotels called for title=%s and location=%s', title, location)
        per_page = per_page or 3

        check_date_from_is_after_than_date_to(date_from=date_from, date_to=date_to)

        res = await self.hotels.get_filtered_by_time(
            date_from=date_from,
            date_to=date_to,
            location=location,
            title=title,
            limit=per_page,
            offset=(page - 1) * per_page,
        )
        logger.info('HotelService: Successfully got %s hotels', len(res))
        return res

    async def get_hotel_id(self, hotel_id: int):
        logger.debug('HotelService.get_hotel_id called for hotel_id=%s', hotel_id)
        res = await self.hotels.get_one_or_none(id=hotel_id)
        if res is None:
            logger.warning('HotelService: Hotel with id %s not found', hotel_id)
            raise HotelNotFoundException
        logger.info('HotelService: Successfully got hotel_id=%s', hotel_id)
        return res

    async def create_hotel(self, hotel_data: HotelAdd):
        logger.debug('HotelService.create_hotel called for hotel=%s with location=%s', hotel_data.title,
                     hotel_data.location)
        res = await self.hotels.add(hotel_data)
        logger.info('HotelService: Successfully added hotel=%s with location=%s', hotel_data.title,
                    hotel_data.location)
        return res

    async def update_hotel(self, hotel_id: int, hotel_data: HotelAdd):
        logger.debug('HotelService.update_hotel called for hotel_id=%s with title=%s and location=%s', hotel_id,
                     hotel_data.title, hotel_data.location)
        res = await self.hotels.edit(hotel_data, id=hotel_id)
        logger.info('HotelService: Successfully updated hotel=%s with title=%s and location=%s', hotel_id,
                    hotel_data.title, hotel_data.location)
        return res

    async def patch_hotel(self, hotel_id: int, hotel_data: HotelPATCH):
        logger.debug('HotelService.patch_hotel called for hotel_id=%s with title=%s and location=%s', hotel_id,
                     hotel_data.title, hotel_data.location)
        res = await self.hotels.edit(hotel_data, exclude_unset=True, id=hotel_id)
        logger.info('HotelService: Successfully updated hotel=%s with title=%s and location=%s', hotel_id,
                    hotel_data.title, hotel_data.location)
        return res

    async def delete_hotel(self, hotel_id: int):
        logger.warning('HotelService.delete_hotel called for hotel_id=%s', hotel_id)
        await self.hotels.delete(id=hotel_id)
        logger.info('HotelService: Successfully deleted hotel_id=%s', hotel_id)
