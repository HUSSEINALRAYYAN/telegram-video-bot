# app/middlewares/errors.py
"""
وسيط معالجة الأخطاء
"""
import logging
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

logger = logging.getLogger(__name__)

class ErrorHandlerMiddleware(BaseMiddleware):
    """وسيط معالجة الأخطاء العامة"""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        try:
            return await handler(event, data)
            
        except TelegramForbiddenError:
            # المستخدم حظر البوت
            logger.warning(f"Bot was blocked by user {data.get(\'event_from_user\', {}).get(\'id\', \'unknown\')}")
            
        except TelegramBadRequest as e:
            # خطأ في طلب تيليغرام
            logger.error(f"Telegram bad request: {str(e)}")
            await self._send_error_message(event, "❌ حدث خطأ في الطلب، يرجى المحاولة مرة أخرى")
            
        except Exception as e:
            # أخطاء عامة أخرى
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            await self._send_error_message(event, "❌ حدث خطأ غير متوقع، يرجى المحاولة لاحقاً")
    
    async def _send_error_message(self, event: TelegramObject, message: str):
        """إرسال رسالة خطأ للمستخدم"""
        try:
            if isinstance(event, Message):
                await event.answer(message)
            elif isinstance(event, CallbackQuery):
                await event.message.answer(message)
                await event.answer()
        except Exception as e:
            logger.error(f"Failed to send error message: {str(e)}")


