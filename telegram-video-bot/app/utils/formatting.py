# app/utils/formatting.py
"""
تنسيق النصوص والرسائل
"""
from typing import Dict
from app.utils.progress import format_speed, format_eta

def format_file_size(bytes_size: int) -> str:
    """تنسيق حجم الملف"""
    if bytes_size < 1024:
        return f"{bytes_size} B"
    elif bytes_size < 1024 * 1024:
        return f"{bytes_size / 1024:.1f} KB"
    elif bytes_size < 1024 * 1024 * 1024:
        return f"{bytes_size / (1024 * 1024):.1f} MB"
    else:
        return f"{bytes_size / (1024 * 1024 * 1024):.1f} GB"

def format_duration(seconds: int) -> str:
    """تنسيق مدة الفيديو"""
    if seconds <= 0:
        return "غير معروف"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"

def format_progress(progress_data: Dict, download_type: str) -> str:
    """تنسيق رسالة التقدم"""
    stage = progress_data.get(\'stage\', \'download\')
    status = progress_data.get(\'status\', \'unknown\')
    percent = progress_data.get(\'percent\', 0)
    
    # رموز التقدم
    progress_bar = create_progress_bar(percent)
    
    if download_type == "audio":
        title = "🎵 <b>تنزيل الصوت</b>"
    else:
        title = "🎬 <b>تنزيل الفيديو</b>"
    
    if stage == \'download\' or stage == \'downloading\':
        downloaded = progress_data.get(\'downloaded_bytes\', 0)
        total = progress_data.get(\'total_bytes\', 0)
        speed = progress_data.get(\'speed\', 0)
        eta = progress_data.get(\'eta\', 0)
        
        text = f"{title}\n\n"
        text += f"📊 {progress_bar} {percent:.1f}%\n\n"
        
        if total > 0:
            text += f"📥 {format_file_size(downloaded)} / {format_file_size(total)}\n"
        
        if speed > 0:
            text += f"⚡ السرعة: {format_speed(speed)}\n"
        
        if eta > 0:
            text += f"⏱ الوقت المتبقي: {format_eta(int(eta))}\n"
    
    elif stage == \'converting\':
        current_time = progress_data.get(\'current_time\', 0)
        total_time = progress_data.get(\'total_time\', 0)
        
        text = f"{title}\n\n"
        text += f"🔄 <b>جاري التحويل...</b>\n\n"
        text += f"📊 {progress_bar} {percent:.1f}%\n\n"
        
        if total_time > 0:
            text += f"⏱ {format_duration(int(current_time))} / {format_duration(int(total_time))}\n"
    
    elif status == \'finished\':
        text = f"{title}\n\n"
        text += f"✅ <b>اكتمل التنزيل!</b>\n\n"
        text += f"📤 جاري إرسال الملف..."
    
    else:
        text = f"{title}\n\n"
        text += f"📊 جاري المعالجة... {percent:.1f}%"
    
    return text

def create_progress_bar(percent: float, length: int = 20) -> str:
    """إنشاء شريط تقدم نصي"""
    filled = int(length * percent / 100)
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}]"

def format_video_info(video_info: Dict) -> str:
    """تنسيق معلومات الفيديو"""
    title = video_info.get(\'title\', \'بدون عنوان\')
    uploader = video_info.get(\'uploader\', \'غير معروف\')
    duration = format_duration(video_info.get(\'duration\', 0))
    view_count = video_info.get(\'view_count\', 0)
    
    text = f"🎬 <b>{title}</b>\n\n"
    text += f"📺 القناة: {uploader}\n"
    text += f"⏱ المدة: {duration}\n"
    
    if view_count > 0:
        text += f"👁 المشاهدات: {view_count:,}\n"
    
    return text

def format_search_results(results: list) -> str:
    """تنسيق نتائج البحث"""
    if not results:
        return "❌ لم يتم العثور على نتائج"
    
    text = f"🔍 <b>نتائج البحث ({len(results)} نتيجة)</b>\n\n"
    
    for i, result in enumerate(results[:5], 1):
        title = result.get(\'title\', \'بدون عنوان\')[:50]
        channel = result.get(\'channel\', \'غير معروف\')
        duration = format_duration(result.get(\'duration\', 0))
        
        text += f"{i}. <b>{title}</b>\n"
        text += f"   📺 {channel} • ⏱ {duration}\n\n"
    
    return text

def escape_html(text: str) -> str:
    """تجنب رموز HTML الخاصة"""
    return (text.replace(\'&\', \'&amp;\')
                .replace(\'<\', \'&lt;\')
                .replace(\'>\', \'&gt;\')
                .replace(\'"\', \'&quot;\')
                .replace(\"\'\", \'&#x27;\'))


