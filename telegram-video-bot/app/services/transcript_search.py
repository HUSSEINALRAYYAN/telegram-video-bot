# app/services/transcript_search.py
"""
خدمة البحث في ترجمات الفيديوهات
"""
import asyncio
from typing import List, Dict, Optional
from youtube_transcript_api import YouTubeTranscriptApi
from app.config import settings

class TranscriptSearchService:
    def __init__(self):
        self.enabled = settings.ENABLE_TRANSCRIPTS_SEARCH
    
    async def search_in_transcripts(self, query: str, max_results: int = 5) -> List[Dict]:
        """البحث في ترجمات الفيديوهات"""
        if not self.enabled:
            return []
        
        try:
            # هذه وظيفة متقدمة تتطلب تطوير إضافي
            # يمكن تطويرها لاحقاً للبحث في قاعدة بيانات من الترجمات
            return []
            
        except Exception as e:
            print(f"خطأ في البحث في الترجمات: {e}")
            return []
    
    async def get_transcript(self, video_id: str, languages: List[str] = [\'ar\', \'en\']) -> Optional[str]:
        """الحصول على ترجمة فيديو محدد"""
        try:
            loop = asyncio.get_event_loop()
            transcript = await loop.run_in_executor(
                None,
                self._fetch_transcript,
                video_id,
                languages
            )
            return transcript
            
        except Exception as e:
            print(f"خطأ في الحصول على الترجمة: {e}")
            return None
    
    def _fetch_transcript(self, video_id: str, languages: List[str]) -> Optional[str]:
        """جلب الترجمة الفعلية"""
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=languages)
            
            # دمج النصوص
            full_text = \' \'.join([entry[\'text\'] for entry in transcript_list])
            return full_text
            
        except Exception:
            return None
    
    def search_in_text(self, text: str, query: str) -> List[Dict]:
        """البحث في نص الترجمة"""
        if not text or not query:
            return []
        
        query_words = query.lower().split()
        text_lower = text.lower()
        
        matches = []
        for word in query_words:
            if word in text_lower:
                # العثور على السياق حول الكلمة
                start_pos = text_lower.find(word)
                context_start = max(0, start_pos - 50)
                context_end = min(len(text), start_pos + len(word) + 50)
                context = text[context_start:context_end]
                
                matches.append({
                    \'word\': word,
                    \'context\': context,
                    \'position\': start_pos
                })
        
        return matches


