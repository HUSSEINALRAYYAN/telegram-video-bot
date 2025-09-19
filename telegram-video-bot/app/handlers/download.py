# app/handlers/download.py
"""
معالج التنزيل والتحويل
"""
import asyncio
import os
from typing import Optional
from aiogram import Router, types, F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest

from app.services.downloader import DownloaderService
from app.utils.formatting import format_file_size, format_duration, format_progress
from app.utils.validators import is_valid_url
from app.config import settings

router = Router()
downloader = DownloaderService()

# قاموس لتتبع عمليات التنزيل النشطة
active_downloads = {}

async def handle_url_download(message: types.Message, url: str, audio_only: bool = False):
    """معالجة تنزيل رابط مباشر"""
    if not is_valid_url(url):
        await message.answer("❌ الرابط غير صحيح أو غير مدعوم")
        return
    
    await show_quality_selection(message, url, audio_only)

async def show_quality_selection(message: types.Message, url: str, audio_only: bool = False, edit: bool = False):
    """عرض خيارات الجودة للمستخدم"""
    status_msg = message if edit else await message.answer("📊 جاري تحليل الفيديو...")
    
    try:
        # الحصول على معلومات الفيديو والجودات المتاحة
        video_info = await downloader.get_video_info(url)
        
        if not video_info:
            text = "❌ لا يمكن الوصول للفيديو أو الرابط غير مدعوم"
            if edit:
                await status_msg.edit_text(text)
            else:
                await status_msg.edit_text(text)
            return
        
        # تنسيق معلومات الفيديو
        info_text = f"""
🎬 <b>{video_info.get(\'title\', \'بدون عنوان\')}</b>

📺 <b>القناة:</b> {video_info.get(\'uploader\', \'غير معروف\')}
⏱ <b>المدة:</b> {format_duration(video_info.get(\'duration\', 0))}
👁 <b>المشاهدات:</b> {video_info.get(\'view_count\', \'غير معروف\'):,}
📅 <b>تاريخ النشر:</b> {video_info.get(\'upload_date\', \'غير معروف\')}

📥 <b>اختر جودة التنزيل:</b>
        """
        
        # إنشاء أزرار الجودة
        builder = InlineKeyboardBuilder()
        
        if audio_only:
            # خيارات الصوت فقط
            audio_qualities = [
                ("🎵 MP3 - 128 kbps", f"download_audio_{url}_128"),
                ("🎵 MP3 - 192 kbps", f"download_audio_{url}_192"),
                ("🎵 MP3 - 256 kbps", f"download_audio_{url}_256"),
                ("🎵 MP3 - 320 kbps", f"download_audio_{url}_320"),
            ]
            
            for text, callback_data in audio_qualities:
                builder.button(text=text, callback_data=callback_data)
        else:
            # خيارات الفيديو
            formats = video_info.get(\'formats\', [])
            video_formats = []
            
            # تصفية وترتيب الجودات
            for fmt in formats:
                if fmt.get(\'vcodec\') != \'none\' and fmt.get(\'height\'):
                    height = fmt[\'height\']
                    ext = fmt.get(\'ext\', \'mp4\')
                    filesize = fmt.get(\'filesize\') or fmt.get(\'filesize_approx\', 0)
                    
                    video_formats.append({
                        \'height\': height,
                        \'ext\': ext,
                        \'format_id\': fmt[\'format_id\'],
                        \'filesize\': filesize
                    })
            
            # ترتيب حسب الجودة
            video_formats.sort(key=lambda x: x[\'height\'], reverse=True)
            
            # إضافة أزرار الفيديو
            for fmt in video_formats[:8]:  # أقصى 8 جودات
                height = fmt[\'height\']
                ext = fmt[\'ext\']
                size_text = ""
                if fmt[\'filesize\'] > 0:
                    size_text = f" ({format_file_size(fmt[\'filesize\'])})"
                
                button_text = f"🎬 {height}p {ext.upper()}{size_text}"
                callback_data = f"download_video_{url}_{fmt[\'format_id\']}"
                builder.button(text=button_text, callback_data=callback_data)
            
            # إضافة خيار الصوت فقط
            builder.button(text="🎵 صوت فقط (MP3)", callback_data=f"download_audio_{url}_192")
        
        # أزرار إضافية
        builder.button(text="🔙 عودة", callback_data="back_to_search")
        builder.adjust(1)
        
        if edit:
            await status_msg.edit_text(info_text, reply_markup=builder.as_markup())
        else:
            await status_msg.edit_text(info_text, reply_markup=builder.as_markup())
            
    except Exception as e:
        error_text = f"❌ خطأ في تحليل الفيديو: {str(e)}"
        if edit:
            await status_msg.edit_text(error_text)
        else:
            await status_msg.edit_text(error_text)

@router.callback_query(F.data.startswith("download_"))
async def handle_download_request(callback: types.CallbackQuery):
    """معالج طلبات التنزيل"""
    try:
        data_parts = callback.data.split("_", 2)
        download_type = data_parts[1]  # video أو audio
        remaining_data = data_parts[2]
        
        if download_type == "audio":
            # تنزيل صوت
            parts = remaining_data.rsplit("_", 1)
            url = parts[0]
            bitrate = int(parts[1])
            await start_audio_download(callback, url, bitrate)
        elif download_type == "video":
            # تنزيل فيديو
            parts = remaining_data.rsplit("_", 1)
            url = parts[0]
            format_id = parts[1]
            await start_video_download(callback, url, format_id)
            
        await callback.answer()
        
    except Exception as e:
        await callback.answer(f"❌ خطأ: {str(e)}", show_alert=True)

async def start_audio_download(callback: types.CallbackQuery, url: str, bitrate: int):
    """بدء تنزيل الصوت"""
    user_id = callback.from_user.id
    
    # التحقق من وجود تنزيل نشط
    if user_id in active_downloads:
        await callback.message.edit_text("⚠️ لديك تنزيل نشط بالفعل، يرجى الانتظار حتى اكتماله")
        return
    
    # إنشاء زر الإلغاء
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ إلغاء التنزيل", callback_data=f"cancel_{user_id}")
    
    progress_msg = await callback.message.edit_text(
        "🎵 <b>بدء تنزيل الصوت...</b>\n\n📊 جاري التحضير...",
        reply_markup=builder.as_markup()
    )
    
    # تسجيل التنزيل النشط
    active_downloads[user_id] = {
        \'message\': progress_msg,
        \'cancelled\': False
    }
    
    try:
        # بدء التنزيل مع تتبع التقدم
        file_path = await downloader.download_audio(
            url, 
            bitrate, 
            progress_callback=lambda progress: update_progress(user_id, progress, "audio")
        )
        
        if user_id in active_downloads and active_downloads[user_id][\'cancelled\']:
            # تم إلغاء التنزيل
            if os.path.exists(file_path):
                os.remove(file_path)
            return
        
        # إرسال الملف
        await send_audio_file(progress_msg, file_path, url)
        
    except Exception as e:
        if user_id in active_downloads:
            await active_downloads[user_id][\'message\'].edit_text(f"❌ فشل في تنزيل الصوت: {str(e)}")
    finally:
        # إزالة التنزيل من القائمة النشطة
        if user_id in active_downloads:
            del active_downloads[user_id]

async def start_video_download(callback: types.CallbackQuery, url: str, format_id: str):
    """بدء تنزيل الفيديو"""
    user_id = callback.from_user.id
    
    # التحقق من وجود تنزيل نشط
    if user_id in active_downloads:
        await callback.message.edit_text("⚠️ لديك تنزيل نشط بالفعل، يرجى الانتظار حتى اكتماله")
        return
    
    # إنشاء زر الإلغاء
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ إلغاء التنزيل", callback_data=f"cancel_{user_id}")
    
    progress_msg = await callback.message.edit_text(
        "🎬 <b>بدء تنزيل الفيديو...</b>\n\n📊 جاري التحضير...",
        reply_markup=builder.as_markup()
    )
    
    # تسجيل التنزيل النشط
    active_downloads[user_id] = {
        \'message\': progress_msg,
        \'cancelled\': False
    }
    
    try:
        # بدء التنزيل مع تتبع التقدم
        file_path = await downloader.download_video(
            url, 
            format_id, 
            progress_callback=lambda progress: update_progress(user_id, progress, "video")
        )
        
        if user_id in active_downloads and active_downloads[user_id][\'cancelled\']:
            # تم إلغاء التنزيل
            if os.path.exists(file_path):
                os.remove(file_path)
            return
        
        # إرسال الملف
        await send_video_file(progress_msg, file_path, url)
        
    except Exception as e:
        if user_id in active_downloads:
            await active_downloads[user_id][\'message\'].edit_text(f"❌ فشل في تنزيل الفيديو: {str(e)}")
    finally:
        # إزالة التنزيل من القائمة النشطة
        if user_id in active_downloads:
            del active_downloads[user_id]

async def update_progress(user_id: int, progress_data: dict, download_type: str):
    """تحديث رسالة التقدم"""
    if user_id not in active_downloads:
        return
    
    try:
        download_info = active_downloads[user_id]
        message = download_info[\'message\']
        
        # تنسيق رسالة التقدم
        progress_text = format_progress(progress_data, download_type)
        
        # إنشاء زر الإلغاء
        builder = InlineKeyboardBuilder()
        builder.button(text="❌ إلغاء التنزيل", callback_data=f"cancel_{user_id}")
        
        await message.edit_text(progress_text, reply_markup=builder.as_markup())
        
    except TelegramBadRequest:
        # تجاهل أخطاء تحرير الرسالة (مثل عدم وجود تغيير)
        pass
    except Exception as e:
        print(f"خطأ في تحديث التقدم: {e}")

@router.callback_query(F.data.startswith("cancel_"))
async def handle_cancel_download(callback: types.CallbackQuery):
    """معالج إلغاء التنزيل"""
    user_id = int(callback.data.split("_")[1])
    
    if user_id in active_downloads:
        active_downloads[user_id][\'cancelled\'] = True
        await callback.message.edit_text("❌ تم إلغاء التنزيل")
    
    await callback.answer("تم إلغاء التنزيل")

async def send_audio_file(message: types.Message, file_path: str, url: str):
    """إرسال ملف الصوت للمستخدم"""
    try:
        # التحقق من حجم الملف
        file_size = os.path.getsize(file_path)
        if file_size > settings.MAX_FILE_SIZE:
            await message.edit_text(
                f"❌ الملف كبير جداً ({format_file_size(file_size)})\n"
                f"الحد الأقصى المسموح: {format_file_size(settings.MAX_FILE_SIZE)}"
            )
            return
        
        # إرسال الملف
        with open(file_path, \'rb\') as audio_file:
            await message.answer_audio(
                audio_file,
                caption=f"🎵 تم تنزيل الصوت بنجاح!\n\n🔗 المصدر: {url}"
            )
        
        await message.edit_text("✅ تم إرسال الملف الصوتي بنجاح!")
        
    except Exception as e:
        await message.edit_text(f"❌ خطأ في إرسال الملف: {str(e)}")
    finally:
        # حذف الملف المؤقت
        if os.path.exists(file_path):
            os.remove(file_path)

async def send_video_file(message: types.Message, file_path: str, url: str):
    """إرسال ملف الفيديو للمستخدم"""
    try:
        # التحقق من حجم الملف
        file_size = os.path.getsize(file_path)
        if file_size > settings.MAX_FILE_SIZE:
            await message.edit_text(
                f"❌ الملف كبير جداً ({format_file_size(file_size)})\n"
                f"الحد الأقصى المسموح: {format_file_size(settings.MAX_FILE_SIZE)}"
            )
            return
        
        # إرسال الملف
        with open(file_path, \'rb\') as video_file:
            await message.answer_video(
                video_file,
                caption=f"🎬 تم تنزيل الفيديو بنجاح!\n\n🔗 المصدر: {url}"
            )
        
        await message.edit_text("✅ تم إرسال الملف بنجاح!")
        
    except Exception as e:
        await message.edit_text(f"❌ خطأ في إرسال الملف: {str(e)}")
    finally:
        # حذف الملف المؤقت
        if os.path.exists(file_path):
            os.remove(file_path)


