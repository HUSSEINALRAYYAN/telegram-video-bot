# app/utils/validators.py
"""
التحقق من صحة المدخلات
"""
import re
from urllib.parse import urlparse
from typing import Optional

def is_valid_url(url: str) -> bool:
    """التحقق من صحة الرابط"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def is_supported_url(url: str) -> bool:
    """التحقق من دعم الرابط بواسطة yt-dlp"""
    if not is_valid_url(url):
        return False
    
    # قائمة المواقع المدعومة الشائعة
    supported_domains = [
        \"youtube.com\", \"youtu.be\", \"youtube-nocookie.com\",
        \"twitter.com\", \"x.com\", \"t.co\",
        \"facebook.com\", \"fb.watch\",
        \"instagram.com\",
        \"tiktok.com\",
        \"reddit.com\",
        \"vimeo.com\",
        \"dailymotion.com\",
        \"soundcloud.com\",
        \"twitch.tv\",
        \"streamable.com\"
    ]
    
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    # إزالة www. إذا وجدت
    if domain.startswith(\"www.\"):
        domain = domain[4:]
    
    return any(supported in domain for supported in supported_domains)

def validate_search_query(query: str) -> Optional[str]:
    """التحقق من صحة استعلام البحث"""
    if not query or not query.strip():
        return "يرجى إدخال كلمة البحث"
    
    query = query.strip()
    
    if len(query) < 2:
        return "كلمة البحث قصيرة جداً (الحد الأدنى حرفان)"
    
    if len(query) > 100:
        return "كلمة البحث طويلة جداً (الحد الأقصى 100 حرف)"
    
    # التحقق من الأحرف المسموحة
    if not re.match(r\"^[\\w\\s\\u0600-\\u06FF\\u0750-\\u077F\\u08A0-\\u08FF\\uFB50-\\uFDFF\\uFE70-\\uFEFF-]+$\", query):
        return "كلمة البحث تحتوي على أحرف غير مسموحة"
    
    return None

def validate_bitrate(bitrate: int) -> bool:
    """التحقق من صحة معدل البت"""
    valid_bitrates = [128, 192, 256, 320]
    return bitrate in valid_bitrates

def validate_file_size(file_path: str, max_size: int) -> bool:
    """التحقق من حجم الملف"""
    try:
        import os
        if not os.path.exists(file_path):
            return False
        
        file_size = os.path.getsize(file_path)
        return file_size <= max_size
    except:
        return False

def sanitize_filename(filename: str) -> str:
    """تنظيف اسم الملف من الأحرف غير المسموحة"""
    # إزالة الأحرف الخاصة
    filename = re.sub(r\"[<>:\"/\\\\|?*]\", \"\", filename)
    
    # إزالة المسافات الزائدة
    filename = re.sub(r\"\\s+\", \" \", filename).strip()
    
    # تحديد الطول الأقصى
    if len(filename) > 100:
        filename = filename[:100]
    
    return filename

def extract_video_id(url: str) -> Optional[str]:
    """استخراج معرف الفيديو من رابط يوتيوب"""
    youtube_patterns = [
        r\"(?:youtube\\.com/watch\\?v=|youtu\\.be/|youtube\\.com/embed/)([a-zA-Z0-9_-]{11})\",
        r\"youtube\\.com/watch\\?.*v=([a-zA-Z0-9_-]{11})\"
    ]
    
    for pattern in youtube_patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None

def is_playlist_url(url: str) -> bool:
    """التحقق من كون الرابط قائمة تشغيل"""
    playlist_indicators = [
        \"playlist?list=\",
        \"&list=\",
        \"/playlist/\",
        \"watch?v=.*&list=\"
    ]
    
    return any(indicator in url for indicator in playlist_indicators)


