import asyncio
import logging
import os
from time import sleep

from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession

from src.database import async_session_maker_null_pool
from src.tasks.celery_app import celery_instance
from src.repositories.bookings import BookingsRepository


@celery_instance.task
def task():
    sleep(5)
    print("Task Completed")


@celery_instance.task
def resize_image(image_path: str):
    logging.info(f"Вызывается функция resizing_image с {image_path}")
    target_widths = [10000, 500, 200]

    with Image.open(image_path) as img:
        original_width, original_height = img.size
        aspect_ratio = original_height / original_width
        name, _ = os.path.splitext(image_path)

        for width in target_widths:
            height = int(width * aspect_ratio)
            resized_img = img.resize((width, height), Image.Resampling.LANCZOS)
            output_path = f"{name}_{height}x{width}.jpg"
            resized_img.save(output_path)
            logging.info(f"Изображения сохранены в {output_path}")


async def get_bookings_with_today_checkin_helper():
    """Асинхронная функция для получения бронирований с заездом сегодня."""
    print("Я запускаюсь")

    # Создаём сессию напрямую
    db: AsyncSession = async_session_maker_null_pool()

    try:
        # Создаём репозиторий из сессии
        bookings_repo = BookingsRepository(db)

        # Вызываем метод репозитория
        bookings = await bookings_repo.get_bookings_with_today_checkin()
        logging.debug(f"{bookings=}")

        await db.commit()
    except Exception:
        await db.rollback()
        raise
    finally:
        await db.close()


@celery_instance.task(name="booking_today_checkin")
def send_mail_to_users_with_today_checkin():
    asyncio.run(get_bookings_with_today_checkin_helper())