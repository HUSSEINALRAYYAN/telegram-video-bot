# app/config.py
"""
إعدادات التطبيق والمتغيرات البيئية
"""
import os
from typing import Optional
from pydantic import BaseSettings, validator
from pathlib import Path

class Settings(BaseSettings):
    # إعدادات البوت الأساسية
    BOT_TOKEN: str
    
    # إعدادات YouTube API (اختياري)
    YT_API_KEY: Optional[str] = None
    
    # مسار التنزيل المؤقت
    DOWNLOAD_DIR: str = "./downloads"
    
    # الحد الأقصى للمهام المتزامنة
    MAX_CONCURRENT_JOBS: int = 3
    
    # معدل البت الافتراضي للصوت
    DEFAULT_AUDIO_BITRATE: int = 192
    
    # تفعيل البحث في الترجمات
    ENABLE_TRANSCRIPTS_SEARCH: bool = True
    
    # إعدادات ACRCloud (اختياري)
    ACR_API_KEY: Optional[str] = None
    ACR_API_SECRET: Optional[str] = None
    
    # إعدادات Redis (اختياري)
    REDIS_URL: Optional[str] = None
    
    # حد حجم الملف (بالبايت) - 2GB
    MAX_FILE_SIZE: int = 2 * 1024 * 1024 * 1024
    
    # مستوى التسجيل
    LOG_LEVEL: str = "INFO"
    
    @validator(\'DOWNLOAD_DIR\')
    def create_download_dir(cls, v):
        Path(v).mkdir(parents=True, exist_ok=True)
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# إنشاء مثيل الإعدادات
settings = Settings()


