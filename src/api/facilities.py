from fastapi import APIRouter
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep
from src.schemas.facilities import FacilitiesAdd
from src.services.facilities import FacilityService

router = APIRouter(prefix="/facilities", tags=["Удобства"])


@router.get("")
@cache(expire=10)
async def get_all_facilities(db: DBDep):
    return await FacilityService(db).get_all_facilities()


@router.post("")
async def add_facility(db: DBDep, facility_data: FacilitiesAdd):
    result = await FacilityService(db).add_facility(facility_data=facility_data)
    return {"status": "ok", "result": result}
