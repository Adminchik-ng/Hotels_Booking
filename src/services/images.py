import logging
import shutil

from fastapi import UploadFile

from src.services.base import BaseService
from src.tasks.tasks import resize_image

logger = logging.getLogger(__name__)


class ImageService(BaseService):

    def upload_file(
            self,
            file: UploadFile,
            # background_tasks: BackgroundTasks
    ):
        logger.debug('ImageService.upload_file called')
        image_path = f"src/static/images/{file.filename}"
        with open(image_path, "wb+") as new_file:
            shutil.copyfileobj(file.file, new_file)

        resize_image.delay(image_path)
        logger.info('ImageService: Image saved to %s, resize task queued', image_path)
        # background_tasks.add_task(resize_image, image_path)
