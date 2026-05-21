import asyncio
import logging
import os
from time import sleep

from PIL import Image

from src.database import async_session_maker_null_pool
from src.tasks.celery_app import celery_instance
from src.utils.db_manager import DBManager


@celery_instance.task
def task():
    sleep(5)
    print("Task Completed")


@celery_instance.task
def resize_image(image_path: str):
    logging.info(f"Вызывается функция resizing_image с {image_path}")
    target_widths = [10000, 500, 200]

    with Image.open(image_path) as img:
        # Сохраняем оригинальное соотношение сторон
        original_width, original_height = img.size
        aspect_ratio = original_height / original_width
        name, _ = os.path.splitext(image_path)

        for width in target_widths:
            # Вычисляем высоту с сохранением пропорций
            height = int(width * aspect_ratio)

            # Создаем новое изображение нужного размера
            resized_img = img.resize((width, height), Image.Resampling.LANCZOS)

            output_path = f"{name}_{height}x{width}.jpg"

            # Сохраняем с качеством 85%
            resized_img.save(output_path)
            logging.info(f"Изображения сохранены в {output_path}")


async def get_bookings_with_today_checkin_helper():
    print("Я запускаюсь")
    async with DBManager(session_factory=async_session_maker_null_pool) as db:
        bookings = await db.bookings.get_bookings_with_today_checkin()
        logging.debug(f"{bookings=}")


@celery_instance.task(name="booking_today_checkin")
def send_mail_to_users_with_today_checkin():
    asyncio.run(get_bookings_with_today_checkin_helper())
