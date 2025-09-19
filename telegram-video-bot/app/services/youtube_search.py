# app/services/youtube_search.py
"""
خدمة البحث في يوتيوب
"""
import asyncio
from typing import List, Dict, Optional
from youtubesearchpython import VideosSearch, Video
from app.config import settings

class YouTubeSearchService:
    def __init__(self):
        self.enable_transcripts = settings.ENABLE_TRANSCRIPTS_SEARCH
    
    async def search(self, query: str, max_results: int = 10) -> List[Dict]:
        """البحث عن الفيديوهات في يوتيوب"""
        try:
            # تشغيل البحث في thread منفصل لتجنب blocking
            loop = asyncio.get_event_loop()
            search_results = await loop.run_in_executor(
                None, 
                self._perform_search, 
                query, 
                max_results
            )
            
            return search_results
            
        except Exception as e:
            print(f"خطأ في البحث: {e}")
            return []
    
    def _perform_search(self, query: str, max_results: int) -> List[Dict]:
        """تنفيذ البحث الفعلي"""
        videos_search = VideosSearch(query, limit=max_results)
        results = videos_search.result()
        
        formatted_results = []
        for video in results.get(\'result\', []):
            try:
                # تحويل المدة من نص إلى ثواني
                duration_text = video.get(\'duration\', \'0:00\')
                duration_seconds = self._parse_duration(duration_text)
                
                formatted_video = {
                    \'id\': video.get(\'id\', \'\'),
                    \'title\': video.get(\'title\', \'بدون عنوان\'),
                    \'channel\': video.get(\'channel\', {}).get(\'name\', \'غير معروف\'),
                    \'duration\': duration_seconds,
                    \'view_count\': video.get(\'viewCount\', {}).get(\'text\', \'0\'),
                    \'thumbnail\': video.get(\'thumbnails\', [{}])[0].get(\'url\', \'\'),
                    \'url\': video.get(\'link\', \'\')
                }
                formatted_results.append(formatted_video)
                
            except Exception as e:
                print(f"خطأ في تنسيق نتيجة البحث: {e}")
                continue
        
        return formatted_results
    
    def _parse_duration(self, duration_text: str) -> int:
        """تحويل نص المدة إلى ثواني"""
        try:
            if not duration_text or duration_text == \'LIVE\':
                return 0
            
            parts = duration_text.split(\":\")
            if len(parts) == 2:  # mm:ss
                minutes, seconds = map(int, parts)
                return minutes * 60 + seconds
            elif len(parts) == 3:  # hh:mm:ss
                hours, minutes, seconds = map(int, parts)
                return hours * 3600 + minutes * 60 + seconds
            else:
                return 0
                
        except (ValueError, AttributeError):
            return 0
    
    async def get_video_details(self, video_id: str) -> Optional[Dict]:
        """الحصول على تفاصيل فيديو محدد"""
        try:
            loop = asyncio.get_event_loop()
            video_info = await loop.run_in_executor(
                None,
                self._get_video_info,
                video_id
            )
            return video_info
            
        except Exception as e:
            print(f"خطأ في الحصول على تفاصيل الفيديو: {e}")
            return None
    
    def _get_video_info(self, video_id: str) -> Dict:
        """الحصول على معلومات الفيديو"""
        video = Video.getInfo(video_id)
        return video


