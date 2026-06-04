import logging

from fastapi import APIRouter
from fastapi_cache.decorator import cache

from src.api.dependencies import FacilitiesServiceDep
from src.schemas.facilities import FacilitiesAdd, Facilities

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/facilities", tags=["Удобства"])


@router.get("", response_model=list[Facilities])
@cache(expire=10)
async def get_all_facilities(facilities_service: FacilitiesServiceDep):
    logger.info("Getting all facilities")
    res = await facilities_service.get_all_facilities()
    logger.info("Successfully got all facilities")
    return res


@router.post("", response_model=Facilities)
async def add_facility(facilities_service: FacilitiesServiceDep, facility_data: FacilitiesAdd):
    logger.info("Adding facility, title=%s", facility_data.title)
    res = await facilities_service.add_facility(facility_data=facility_data)
    logger.info("Successfully added facility, title=%s", facility_data.title)
    return res
