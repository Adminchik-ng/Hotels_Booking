from src.schemas.facilities import FacilitiesAdd
from src.services.base import BaseService
from src.tasks.tasks import task


class FacilityService(BaseService):
    async def add_facility(self, facility_data: FacilitiesAdd):
        result = await self.db.facilities.add(facility_data)
        await self.db.commit()
        return result

    async def get_all_facilities(self):
        task.delay()
        return await self.db.facilities.get_all()
