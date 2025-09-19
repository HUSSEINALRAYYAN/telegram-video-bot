# app/services/audio_identify.py
"""
خدمة تحديد الأغاني (اختياري - ACRCloud/AudD)
"""
import asyncio
from typing import Optional, Dict
from app.config import settings

class AudioIdentifyService:
    def __init__(self):
        self.acr_api_key = settings.ACR_API_KEY
        self.acr_api_secret = settings.ACR_API_SECRET
        self.enabled = bool(self.acr_api_key and self.acr_api_secret)
    
    async def identify_audio(self, audio_file_path: str) -> Optional[Dict]:
        """تحديد الأغنية من ملف صوتي"""
        if not self.enabled:
            return None
        
        try:
            # تطبيق ACRCloud API
            # هذا يتطلب مكتبة acrcloud إضافية
            # pip install acrcloud
            
            # مثال على التطبيق:
            # from acrcloud.recognizer import ACRCloudRecognizer
            # \n# config = {
            # #     \"host\": \"identify-eu-west-1.acrcloud.com\",
            # #     \"access_key\": self.acr_api_key,
            # #     \"access_secret\": self.acr_api_secret,
            # #     \"timeout\": 10
            # # }
            # \n# recognizer = ACRCloudRecognizer(config)
            # # result = recognizer.recognize_by_file(audio_file_path, 0)
            
            # للآن نعيد None حتى يتم تفعيل الخدمة
            return None
            
        except Exception as e:
            print(f"خطأ في تحديد الأغنية: {e}")
            return None
    
    async def search_by_lyrics(self, lyrics: str) -> Optional[Dict]:
        """البحث عن أغنية بالكلمات"""
        if not lyrics:
            return None
        
        try:
            # يمكن استخدام APIs مثل Genius أو LyricFind
            # أو البحث في يوتيوب بالكلمات مع فلتر الموسيقى
            
            from app.services.youtube_search import YouTubeSearchService
            youtube_service = YouTubeSearchService()
            
            # إضافة كلمات مفتاحية للموسيقى
            music_query = f"{lyrics} song music"
            results = await youtube_service.search(music_query, max_results=5)
            
            return results[0] if results else None
            
        except Exception as e:
            print(f"خطأ في البحث بالكلمات: {e}")
            return None


