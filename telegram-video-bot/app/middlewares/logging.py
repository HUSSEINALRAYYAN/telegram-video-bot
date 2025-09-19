# app/middlewares/logging.py
"""
وسيط تسجيل العمليات
"""
import logging
import time
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseMiddleware):
    """وسيط تسجيل جميع الأحداث والطلبات"""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        start_time = time.time()
        
        # الحصول على معلومات المستخدم
        user: User = data.get(\'event_from_user\')
        user_info = f"User {user.id} (@{user.username})" if user else "Unknown user"
        
        # تسجيل بداية الطلب
        event_type = type(event).__name__
        logger.info(f"📥 {event_type} from {user_info}")
        
        try:
            # تنفيذ المعالج
            result = await handler(event, data)
            
            # حساب وقت التنفيذ
            execution_time = time.time() - start_time
            logger.info(f"✅ {event_type} processed in {execution_time:.2f}s")
            
            return result
            
        except Exception as e:
            # تسجيل الأخطاء
            execution_time = time.time() - start_time
            logger.error(f"❌ {event_type} failed after {execution_time:.2f}s: {str(e)}")
            raise


