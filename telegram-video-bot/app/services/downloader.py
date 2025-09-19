# app/services/downloader.py
"""
خدمة التنزيل الرئيسية باستخدام yt-dlp
"""
import asyncio
import os
import tempfile
from typing import Optional, Dict, Callable, Any
import yt_dlp
from app.config import settings
from app.services.ffmpeg import FFmpegService

class DownloaderService:
    def __init__(self):
        self.download_dir = settings.DOWNLOAD_DIR
        self.ffmpeg_service = FFmpegService()
        
        # إعدادات yt-dlp الأساسية
        self.base_opts = {
            \"outtmpl\": os.path.join(self.download_dir, \"%(title)s.%(ext)s\"),
            \"format\": \"best\",
            \"noplaylist\": True,
            \"extractaudio\": False,
            \"audioformat\": \"mp3\",
            \"audioquality\": \"192\",
            \"embed_subs\": False,
            \"writesubtitles\": False,
            \"writeautomaticsub\": False,
        }
    
    async def get_video_info(self, url: str) -> Optional[Dict]:
        """الحصول على معلومات الفيديو"""
        try:
            loop = asyncio.get_event_loop()
            info = await loop.run_in_executor(
                None,
                self._extract_info,
                url
            )
            return info
            
        except Exception as e:
            print(f"خطأ في استخراج معلومات الفيديو: {e}")
            return None
    
    def _extract_info(self, url: str) -> Dict:
        """استخراج معلومات الفيديو"""
        opts = self.base_opts.copy()
        opts[\"quiet\"] = True
        opts[\"no_warnings\"] = True
        
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info
    
    async def download_video(self, url: str, format_id: str, progress_callback: Optional[Callable] = None) -> str:
        """تنزيل فيديو بجودة محددة"""
        try:
            # إنشاء ملف مؤقت
            temp_file = tempfile.NamedTemporaryFile(
                dir=self.download_dir,
                suffix=\".%(ext)s\",
                delete=False
            )
            temp_file.close()
            
            opts = self.base_opts.copy()
            opts[\"format\"] = format_id
            opts[\"outtmpl\"] = temp_file.name
            
            if progress_callback:
                opts[\"progress_hooks\"] = [lambda d: self._progress_hook(d, progress_callback)]
            
            loop = asyncio.get_event_loop()
            final_path = await loop.run_in_executor(
                None,
                self._download_with_ytdl,
                url,
                opts
            )
            
            return final_path
            
        except Exception as e:
            print(f"خطأ في تنزيل الفيديو: {e}")
            raise
    
    async def download_audio(self, url: str, bitrate: int = 192, progress_callback: Optional[Callable] = None) -> str:
        """تنزيل وتحويل الصوت إلى MP3"""
        try:
            # تنزيل أفضل جودة صوت أولاً
            temp_file = tempfile.NamedTemporaryFile(
                dir=self.download_dir,
                suffix=\".%(ext)s\",
                delete=False
            )
            temp_file.close()
            
            opts = self.base_opts.copy()
            opts[\"format\"] = \"bestaudio/best\"
            opts[\"outtmpl\"] = temp_file.name
            
            if progress_callback:
                opts[\"progress_hooks\"] = [lambda d: self._progress_hook(d, progress_callback, \"download\")]
            
            loop = asyncio.get_event_loop()
            audio_path = await loop.run_in_executor(
                None,
                self._download_with_ytdl,
                url,
                opts
            )
            
            # تحويل إلى MP3 بالجودة المطلوبة
            mp3_path = audio_path.rsplit(\".\", 1)[0] + \".mp3\"
            
            await self.ffmpeg_service.convert_to_mp3(
                audio_path,
                mp3_path,
                bitrate,
                progress_callback=lambda p: progress_callback(p) if progress_callback else None
            )
            
            # حذف الملف الأصلي
            if os.path.exists(audio_path) and audio_path != mp3_path:
                os.remove(audio_path)
            
            return mp3_path
            
        except Exception as e:
            print(f"خطأ في تنزيل الصوت: {e}")
            raise
    
    def _download_with_ytdl(self, url: str, opts: Dict) -> str:
        """تنزيل باستخدام yt-dlp"""
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
            
            # العثور على الملف المنزل
            info = ydl.extract_info(url, download=False)
            filename = ydl.prepare_filename(info)
            
            return filename
    
    def _progress_hook(self, d: Dict, callback: Callable, stage: str = \"download\"):
        """معالج تقدم التنزيل"""
        try:
            if d[\"status\"] == \"downloading\":
                progress_data = {
                    \"stage\": stage,
                    \"status\": \"downloading\",
                    \"downloaded_bytes\": d.get(\"downloaded_bytes\", 0),
                    \"total_bytes\": d.get(\"total_bytes\") or d.get(\"total_bytes_estimate\", 0),
                    \"speed\": d.get(\"speed\", 0),
                    \"eta\": d.get(\"eta\", 0),
                    \"percent\": 0
                }
                
                if progress_data[\"total_bytes\"] > 0:
                    progress_data[\"percent\"] = (progress_data[\"downloaded_bytes\"] / progress_data[\"total_bytes\"]) * 100
                
                # استدعاء callback في thread منفصل لتجنب blocking
                asyncio.create_task(self._async_callback(callback, progress_data))
                
            elif d[\"status\"] == \"finished\":
                progress_data = {
                    \"stage\": stage,
                    \"status\": \"finished\",
                    \"filename\": d.get(\"filename\", \"\"),
                    \"percent\": 100
                }
                asyncio.create_task(self._async_callback(callback, progress_data))
                
        except Exception as e:
            print(f"خطأ في معالج التقدم: {e}")
    
    async def _async_callback(self, callback: Callable, data: Dict):
        """استدعاء callback بشكل غير متزامن"""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(data)
            else:
                callback(data)
        except Exception as e:
            print(f"خطأ في callback: {e}")


