# app/bot.py
"""
إعداد وتشغيل بوت تيليغرام الرئيسي
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from app.config import settings
from app.handlers import start, help, search, download, inline
from app.middlewares.logging import LoggingMiddleware
from app.middlewares.errors import ErrorHandlerMiddleware

logger = logging.getLogger(__name__)

async def main():
    """تشغيل البوت الرئيسي"""
    # إنشاء مثيل البوت
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # إنشاء موزع الأحداث
    dp = Dispatcher()
    
    # تسجيل الـ middlewares
    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())
    dp.inline_query.middleware(LoggingMiddleware())
    
    dp.message.middleware(ErrorHandlerMiddleware())
    dp.callback_query.middleware(ErrorHandlerMiddleware())
    dp.inline_query.middleware(ErrorHandlerMiddleware())
    
    # تسجيل المعالجات
    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(search.router)
    dp.include_router(download.router)
    dp.include_router(inline.router)
    
    try:
        logger.info("🚀 بدء تشغيل البوت...")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"خطأ في تشغيل البوت: {e}")
    finally:
        await bot.session.close()


