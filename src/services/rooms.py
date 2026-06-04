import logging
from datetime import date

from src.exception import (
    check_date_from_is_after_than_date_to,
    RoomNotFoundException, HotelNotFoundException,
)
from src.repositories.facilities import RoomsFacilitiesRepository
from src.repositories.hotels import HotelsRepository
from src.repositories.rooms import RoomsRepository
from src.schemas.facilities import RoomFacilitiesAdd
from src.schemas.rooms import (
    RoomRequest,
    RoomAdd,
    RoomPatchRequest,
    RoomPatch,
)
from src.services.base import BaseService

logger = logging.getLogger(__name__)


class RoomService(BaseService):
    def __init__(
            self,
            rooms_repo: RoomsRepository,
            rooms_facilities_repo: RoomsFacilitiesRepository,
            hotels_repo: HotelsRepository,
    ):
        self.rooms = rooms_repo
        self.rooms_facilities = rooms_facilities_repo
        self.hotels = hotels_repo

    async def get_rooms(
            self,
            hotel_id: int,
            date_from: date,
            date_to: date,
    ):
        logger.debug('RoomService.get_rooms called')
        check_date_from_is_after_than_date_to(date_from=date_from, date_to=date_to)

        res = await self.rooms.get_filtered_by_time(
            hotel_id=hotel_id, date_from=date_from, date_to=date_to
        )
        logger.info('RoomService: Successfully got %s rooms from hotel_id=%s', len(res), hotel_id)
        return res

    async def get_room_id(self, hotel_id: int, room_id: int):
        logger.debug('RoomService.get_room_id called  with hotel_id=%s room_id=%s', hotel_id, room_id)
        res = await self.rooms.get_one_with_rels(id=room_id, hotel_id=hotel_id)
        logger.info('RoomService: Successfully got room_id=%s from hotel_id=%s', room_id, hotel_id)
        return res

    async def create_room(self, hotel_id: int, room_data: RoomRequest):
        logger.debug('RoomService.create_room called')
        await self.get_hotel_with_check(hotel_id=hotel_id)

        _room_data = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
        room = await self.rooms.add(_room_data)
        logger.info('RoomService: Successfully created room: title=%s, price=%s, quantity=%s', room_data.title,
                    room_data.price, room_data.quantity)

        if room_data.facilities_ids:
            rooms_facilities_data = [
                RoomFacilitiesAdd(room_id=room.id, facility_id=f_id)
                for f_id in room_data.facilities_ids
            ]
            await self.rooms_facilities.add_bulk(rooms_facilities_data)
            logger.info('RoomService: Successfully added facilities for room: title=%s, price=%s, quantity=%s',
                        room_data.title, room_data.price, room_data.quantity)

        return room

    async def delete_room(self, hotel_id: int, room_id: int):
        await self.get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)
        logger.warning('RoomService.delete_room called with hotel_id=%s room_id=%s', hotel_id, room_id)
        await self.rooms.delete(id=room_id, hotel_id=hotel_id)
        logger.info('RoomService: Successfully deleted room_id=%s in hotel_id=%s ', room_id, hotel_id)

    async def update_room(self, hotel_id: int, room_id: int, room_data: RoomRequest):
        logger.debug('RoomService.update_room called')
        await self.get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)

        await self.rooms_facilities.set_room_facilities(
            room_id, room_data.facilities_ids
        )
        room_data = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
        res = await self.rooms.edit(room_data, id=room_id)
        logger.info('RoomService: Successfully updated room in hotel_id=%s: title=%s, price=%s, quantity=%s',
                    hotel_id, room_data.title, room_data.price, room_data.quantity)
        return res

    async def patch_hotel(
            self, hotel_id: int, room_id: int, room_data: RoomPatchRequest
    ):
        logger.debug('RoomService.patch_hotel called')
        await self.get_hotel_with_check(hotel_id=hotel_id)
        await self.get_room_with_check(room_id=room_id)

        _room_data_dict = room_data.model_dump(exclude_unset=True)
        if "facilities_ids" in _room_data_dict:
            await self.rooms_facilities.set_room_facilities(
                room_id, _room_data_dict["facilities_ids"]
            )
        room_data = RoomPatch(**_room_data_dict)
        res = await self.rooms.edit(
            room_data, exclude_unset=True, hotel_id=hotel_id, id=room_id
        )
        logger.info('RoomService: Successfully patched room_id=%s in hotel_id=%s: title=%s, price=%s, quantity=%s',
                    room_id, hotel_id, room_data.title, room_data.price, room_data.quantity)
        return res

    async def get_room_with_check(self, room_id: int):
        logger.debug('RoomService.get_room_with_check called')
        res = await self.rooms.get_one_or_none(id=room_id)
        if res is None:
            logger.error('RoomService: Room_id=%s not found', room_id)
            raise RoomNotFoundException
        logger.info('RoomService: Successfully got room_id=%s', room_id)
        return res

    async def get_hotel_with_check(self, hotel_id: int):
        logger.debug('RoomService.get_hotel_with_check called')
        res = await self.hotels.get_one_or_none(id=hotel_id)
        if res is None:
            logger.error('HotelService: Hotel_id=%s not found', hotel_id)
            raise HotelNotFoundException
        logger.info('HotelService: Successfully got hotel_id=%s', hotel_id)
        return res
