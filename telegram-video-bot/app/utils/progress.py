# app/utils/progress.py
"""
حساب التقدم والوقت المتبقي
"""
import time
from typing import Dict, Optional

class ProgressTracker:
    def __init__(self):
        self.start_time = time.time()
        self.last_update = self.start_time
        self.last_bytes = 0
        self.speeds = []  # لحساب متوسط السرعة
    
    def update(self, downloaded_bytes: int, total_bytes: int) -> Dict:
        """تحديث التقدم وحساب الإحصائيات"""
        current_time = time.time()
        elapsed_time = current_time - self.start_time
        
        # حساب النسبة المئوية
        percent = (downloaded_bytes / total_bytes * 100) if total_bytes > 0 else 0
        
        # حساب السرعة الحالية
        time_diff = current_time - self.last_update
        bytes_diff = downloaded_bytes - self.last_bytes
        
        current_speed = bytes_diff / time_diff if time_diff > 0 else 0
        
        # إضافة السرعة للقائمة (الاحتفاظ بآخر 10 قيم)
        self.speeds.append(current_speed)
        if len(self.speeds) > 10:
            self.speeds.pop(0)
        
        # حساب متوسط السرعة
        avg_speed = sum(self.speeds) / len(self.speeds) if self.speeds else 0
        
        # حساب الوقت المتبقي
        remaining_bytes = total_bytes - downloaded_bytes
        eta = remaining_bytes / avg_speed if avg_speed > 0 else 0
        
        # تحديث القيم للمرة القادمة
        self.last_update = current_time
        self.last_bytes = downloaded_bytes
        
        return {
            \"percent\": percent,
            \"downloaded_bytes\": downloaded_bytes,
            \"total_bytes\": total_bytes,
            \"speed\": avg_speed,
            \"eta\": eta,
            \"elapsed_time\": elapsed_time
        }

def calculate_eta(downloaded: int, total: int, speed: float) -> int:
    """حساب الوقت المتبقي بالثواني"""
    if speed <= 0 or total <= 0:
        return 0
    
    remaining = total - downloaded
    return int(remaining / speed)

def calculate_ffmpeg_progress(current_time: float, total_time: float) -> float:
    """حساب تقدم FFmpeg"""
    if total_time <= 0:
        return 0
    
    return min((current_time / total_time) * 100, 100)

def format_speed(bytes_per_second: float) -> str:
    """تنسيق السرعة بوحدة مناسبة"""
    if bytes_per_second < 1024:
        return f"{bytes_per_second:.1f} B/s"
    elif bytes_per_second < 1024 * 1024:
        return f"{bytes_per_second / 1024:.1f} KB/s"
    elif bytes_per_second < 1024 * 1024 * 1024:
        return f"{bytes_per_second / (1024 * 1024):.1f} MB/s"
    else:
        return f"{bytes_per_second / (1024 * 1024 * 1024):.1f} GB/s"

def format_eta(seconds: int) -> str:
    """تنسيق الوقت المتبقي"""
    if seconds <= 0:
        return "غير معروف"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    elif minutes > 0:
        return f"{minutes:02d}:{secs:02d}"
    else:
        return f"{secs}ث"


