import logging

from sqlalchemy import delete, select, insert

from src.models.facilities import FacilitiesOrm, RoomsFacilitiesOrm
from src.repositories.base import BaseRepository
from src.repositories.mappers.mappers import (
    FacilitiesDataMapper,
    RoomsFacilitiesDataMapper,
)

logger = logging.getLogger(__name__)


class FacilitiesRepository(BaseRepository):
    model = FacilitiesOrm
    mapper = FacilitiesDataMapper


class RoomsFacilitiesRepository(BaseRepository):
    model = RoomsFacilitiesOrm
    mapper = RoomsFacilitiesDataMapper

    async def set_room_facilities(
            self, room_id: int, facilities_ids: list[int] | None
    ) -> None:
        logger.debug("RoomsFacilitiesRepository.set_room_facilities called")
        query = select(self.model.facility_id).filter_by(room_id=room_id)

        res = await self.session.execute(query)
        current_facilities: list[int] = res.scalars().all()
        current_facilities_ids = set(current_facilities)
        requested_facilities_ids = set(facilities_ids)

        facilities_ids_to_add = list(requested_facilities_ids - current_facilities_ids)
        facilities_ids_to_remove = list(
            current_facilities_ids - requested_facilities_ids
        )

        print(facilities_ids_to_add, facilities_ids_to_remove)
        if facilities_ids_to_add:
            add_m2m_facilities_stmt = insert(self.model).values(
                [
                    {"room_id": room_id, "facility_id": f_id}
                    for f_id in facilities_ids_to_add
                ]
            )
            await self.session.execute(add_m2m_facilities_stmt)

        if facilities_ids_to_remove:
            remove_m2m_facilities_stmt = delete(self.model).filter(
                self.model.room_id == room_id,
                self.model.facility_id.in_(facilities_ids_to_remove),
            )
            await self.session.execute(remove_m2m_facilities_stmt)
