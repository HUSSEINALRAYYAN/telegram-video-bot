# app/handlers/search.py
"""
معالج البحث والاستعلامات
"""
import asyncio
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest

from app.services.youtube_search import YouTubeSearchService
from app.services.transcript_search import TranscriptSearchService
from app.utils.formatting import format_video_info, format_duration
from app.utils.validators import is_valid_url

router = Router()
search_service = YouTubeSearchService()
transcript_service = TranscriptSearchService()

@router.message(Command("q"))
async def search_command(message: types.Message):
    """معالج أمر البحث /q"""
    query = message.text.replace("/q", "").strip()
    if not query:
        await message.answer("❌ يرجى إدخال كلمة البحث بعد الأمر\nمثال: <code>/q أغنية جميلة</code>")
        return
    
    await perform_search(message, query)

@router.message(Command("audio"))
async def audio_search_command(message: types.Message):
    """معالج أمر البحث الصوتي /audio"""
    query = message.text.replace("/audio", "").strip()
    if not query:
        await message.answer("❌ يرجى إدخال رابط أو كلمة البحث بعد الأمر\nمثال: <code>/audio أغنية جميلة</code>")
        return
    
    # إذا كان رابط، انتقل مباشرة للتنزيل
    if is_valid_url(query):
        from app.handlers.download import handle_url_download
        await handle_url_download(message, query, audio_only=True)
    else:
        await perform_search(message, query, audio_only=True)

@router.message(Command("url"))
async def url_command(message: types.Message):
    """معالج أمر الرابط /url"""
    url = message.text.replace("/url", "").strip()
    if not url:
        await message.answer("❌ يرجى إدخال الرابط بعد الأمر\nمثال: <code>/url https://youtube.com/watch?v=...</code>")
        return
    
    if not is_valid_url(url):
        await message.answer("❌ الرابط غير صحيح، يرجى التأكد من صحة الرابط")
        return
    
    from app.handlers.download import handle_url_download
    await handle_url_download(message, url)

@router.message(F.text.regexp(r\'https?://\'))
async def handle_url_message(message: types.Message):
    """معالج الروابط المرسلة مباشرة"""
    url = message.text.strip()
    if is_valid_url(url):
        from app.handlers.download import handle_url_download
        await handle_url_download(message, url)
    else:
        await message.answer("❌ الرابط غير مدعوم أو غير صحيح")

async def perform_search(message: types.Message, query: str, audio_only: bool = False):
    """تنفيذ عملية البحث"""
    status_msg = message if message.text.startswith("/q") or message.text.startswith("/audio") else await message.answer("🔍 جاري البحث...")
    
    try:
        # البحث العادي
        results = await search_service.search(query, max_results=10)
        
        # البحث في الترجمات إذا كان مفعلاً
        transcript_results = []
        if search_service.enable_transcripts:
            transcript_results = await transcript_service.search_in_transcripts(query, max_results=5)
        
        # دمج النتائج
        all_results = results + transcript_results
        
        if not all_results:
            await status_msg.edit_text("❌ لم يتم العثور على نتائج للبحث المطلوب")
            return
        
        # إنشاء لوحة الأزرار
        builder = InlineKeyboardBuilder()
        
        for i, result in enumerate(all_results[:15]):  # أقصى 15 نتيجة
            title = result.get(\'title\', \'بدون عنوان\')[:50]
            duration = format_duration(result.get(\'duration\', 0))
            button_text = f"🎬 {title}"
            if duration:
                button_text += f" ({duration})"
            
            callback_data = f"select_{result[\'id\']}_{audio_only}"
            builder.button(text=button_text, callback_data=callback_data)
        
        builder.adjust(1)  # زر واحد في كل صف
        
        search_text = f"🔍 <b>نتائج البحث عن:</b> {query}\n\n"
        search_text += f"📊 تم العثور على {len(all_results)} نتيجة\n"
        search_text += "👆 اختر الفيديو المطلوب:"
        
        await status_msg.edit_text(
            search_text,
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        await status_msg.edit_text(f"❌ خطأ في البحث: {str(e)}")

@router.callback_query(F.data.startswith("select_"))
async def handle_video_selection(callback: types.CallbackQuery):
    """معالج اختيار الفيديو من نتائج البحث"""
    try:
        data_parts = callback.data.split("_")
        video_id = data_parts[1]
        audio_only = data_parts[2] == "True"
        
        # الحصول على معلومات الفيديو
        video_url = f"https://youtube.com/watch?v={video_id}"
        
        from app.handlers.download import show_quality_selection
        await show_quality_selection(callback.message, video_url, audio_only, edit=True)
        
        await callback.answer()
        
    except Exception as e:
        await callback.answer(f"❌ خطأ: {str(e)}", show_alert=True)

@router.callback_query(F.data == "back_to_search")
async def back_to_search(callback: types.CallbackQuery):
    """العودة لنتائج البحث"""
    await callback.message.edit_text("🔍 يرجى إجراء بحث جديد باستخدام /q أو /audio")
    await callback.answer()


