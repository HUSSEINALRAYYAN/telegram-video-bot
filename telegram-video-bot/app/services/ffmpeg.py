# app/services/ffmpeg.py
"""
خدمة تحويل الصوت والفيديو باستخدام FFmpeg
"""
import asyncio
import os
import subprocess
import re
from typing import Optional, Callable
from app.utils.progress import calculate_ffmpeg_progress

class FFmpegService:
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
    
    def _find_ffmpeg(self) -> str:
        """العثور على مسار FFmpeg"""
        # محاولة العثور على FFmpeg في النظام
        try:
            result = subprocess.run([\"which\", \"ffmpeg\"], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        
        # مسارات افتراضية
        possible_paths = [
            \"/usr/bin/ffmpeg\",
            \"/usr/local/bin/ffmpeg\",
            \"ffmpeg\"  # في PATH
        ]
        
        for path in possible_paths:
            try:
                subprocess.run([path, \"-version\"], capture_output=True, check=True)
                return path
            except:
                continue
        
        raise RuntimeError("FFmpeg غير مثبت أو غير موجود في النظام")
    
    async def convert_to_mp3(self, input_path: str, output_path: str, bitrate: int = 192, progress_callback: Optional[Callable] = None) -> str:
        """تحويل ملف صوتي إلى MP3"""
        try:
            # الحصول على مدة الملف أولاً
            duration = await self._get_duration(input_path)
            
            # أمر التحويل
            cmd = [
                self.ffmpeg_path,
                \"-i\", input_path,
                \"-codec:a\", \"libmp3lame\",
                \"-b:a\", f\"{bitrate}k\",
                \"-y\",  # الكتابة فوق الملف الموجود
                output_path
            ]
            
            # تشغيل التحويل مع تتبع التقدم
            await self._run_ffmpeg_with_progress(cmd, duration, progress_callback)
            
            return output_path
            
        except Exception as e:
            print(f"خطأ في تحويل الصوت: {e}")
            raise
    
    async def convert_video(self, input_path: str, output_path: str, video_codec: str = \"libx264\", audio_codec: str = \"aac\", progress_callback: Optional[Callable] = None) -> str:
        """تحويل فيديو إلى صيغة أخرى"""
        try:
            duration = await self._get_duration(input_path)
            
            cmd = [
                self.ffmpeg_path,
                \"-i\", input_path,
                \"-codec:v\", video_codec,
                \"-codec:a\", audio_codec,
                \"-y\",
                output_path
            ]
            
            await self._run_ffmpeg_with_progress(cmd, duration, progress_callback)
            
            return output_path
            
        except Exception as e:
            print(f"خطأ في تحويل الفيديو: {e}")
            raise
    
    async def extract_audio(self, input_path: str, output_path: str, progress_callback: Optional[Callable] = None) -> str:
        """استخراج الصوت من فيديو"""
        try:
            duration = await self._get_duration(input_path)
            
            cmd = [
                self.ffmpeg_path,
                \"-i\", input_path,
                \"-vn\",  # بدون فيديو
                \"-codec:a\", \"libmp3lame\",
                \"-y\",
                output_path
            ]
            
            await self._run_ffmpeg_with_progress(cmd, duration, progress_callback)
            
            return output_path
            
        except Exception as e:
            print(f"خطأ في استخراج الصوت: {e}")
            raise
    
    async def _get_duration(self, file_path: str) -> float:
        """الحصول على مدة الملف بالثواني"""
        try:
            cmd = [
                self.ffmpeg_path,
                \"-i\", file_path,
                \"-f\", \"null\",
                \"-\"
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            # البحث عن مدة الملف في stderr
            duration_match = re.search(r\"Duration: (\\d{2}):(\\d{2}):(\\d{2}\\.\\d{2})\", stderr.decode())
            if duration_match:
                hours, minutes, seconds = duration_match.groups()
                total_seconds = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
                return total_seconds
            
            return 0.0
            
        except Exception as e:
            print(f"خطأ في الحصول على مدة الملف: {e}")
            return 0.0
    
    async def _run_ffmpeg_with_progress(self, cmd: list, duration: float, progress_callback: Optional[Callable] = None):
        """تشغيل FFmpeg مع تتبع التقدم"""
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # تتبع التقدم إذا كان callback متوفر
            if progress_callback and duration > 0:
                await self._monitor_progress(process, duration, progress_callback)
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                raise RuntimeError(f"FFmpeg failed: {stderr.decode()}")
            
        except Exception as e:
            print(f"خطأ في تشغيل FFmpeg: {e}")
            raise
    
    async def _monitor_progress(self, process, duration: float, progress_callback: Callable):
        """مراقبة تقدم FFmpeg"""
        try:
            while process.returncode is None:
                # قراءة سطر من stderr
                line = await process.stderr.readline()
                if not line:
                    break
                
                line_text = line.decode().strip()
                
                # البحث عن معلومات التقدم
                time_match = re.search(r\"time=(\\d{2}):(\\d{2}):(\\d{2}\\.\\d{2})\", line_text)
                if time_match:
                    hours, minutes, seconds = time_match.groups()
                    current_time = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
                    
                    progress_percent = (current_time / duration) * 100 if duration > 0 else 0
                    
                    progress_data = {
                        \"stage\": \"converting\",
                        \"status\": \"converting\",
                        \"percent\": min(progress_percent, 100),
                        \"current_time\": current_time,
                        \"total_time\": duration
                    }
                    
                    # استدعاء callback
                    if asyncio.iscoroutinefunction(progress_callback):
                        await progress_callback(progress_data)
                    else:
                        progress_callback(progress_data)
                
                await asyncio.sleep(0.1)  # تجنب استهلاك CPU مفرط
                
        except Exception as e:
            print(f"خطأ في مراقبة التقدم: {e}")
    
    async def get_file_info(self, file_path: str) -> dict:
        """الحصول على معلومات الملف"""
        try:
            cmd = [
                self.ffmpeg_path,
                \"-i\", file_path,
                \"-f\", \"null\",
                \"-\"
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            stderr_text = stderr.decode()
            
            info = {
                \"duration\": 0,
                \"bitrate\": 0,
                \"size\": os.path.getsize(file_path) if os.path.exists(file_path) else 0
            }
            
            # استخراج المدة
            duration_match = re.search(r\"Duration: (\\d{2}):(\\d{2}):(\\d{2}\\.\\d{2})\", stderr_text)
            if duration_match:
                hours, minutes, seconds = duration_match.groups()
                info[\"duration\"] = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
            
            # استخراج معدل البت
            bitrate_match = re.search(r\"bitrate: (\\d+) kb/s\", stderr_text)
            if bitrate_match:
                info[\"bitrate\"] = int(bitrate_match.group(1))
            
            return info
            
        except Exception as e:
            print(f"خطأ في الحصول على معلومات الملف: {e}")
            return {}


