import logging

from fastapi import APIRouter, UploadFile

from src.services.images import ImageService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/images", tags=["Изображение отелей"])


@router.post("")
def upload_file(
        file: UploadFile,
        # background_tasks: BackgroundTasks
):
    logger.info("Uploading file %s", file.filename)
    ImageService().upload_file(file=file)
    logger.info("Successfully uploaded file %s", file.filename)
