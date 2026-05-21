from fastapi import APIRouter, UploadFile

from src.services.images import ImageService

router = APIRouter(prefix="/images", tags=["Изображение отелей"])


@router.post("")
def upload_file(
    file: UploadFile,
    # background_tasks: BackgroundTasks
):
    ImageService().upload_file(file=file)
