import logging

from src.repositories.facilities import FacilitiesRepository
from src.schemas.facilities import FacilitiesAdd
from src.services.base import BaseService
from src.tasks.tasks import task

logger = logging.getLogger(__name__)


class FacilityService(BaseService):
    def __init__(
            self,
            facilities_repo: FacilitiesRepository,
    ):
        self.facilities = facilities_repo

    async def add_facility(self, facility_data: FacilitiesAdd):
        logger.debug("FacilityService.add_facility called with facility=%s", facility_data.title)
        result = await self.facilities.add(facility_data)
        logger.info("FacilityService: Successfully added facility=%s", facility_data.title)
        return result

    async def get_all_facilities(self):
        logger.debug("FacilityService.get_all_facilities called")
        task.delay()
        res = await self.facilities.get_all()
        logger.info("FacilityService: Successfully fetched all facilities")
        return res
