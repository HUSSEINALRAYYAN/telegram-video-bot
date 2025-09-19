# app/handlers/inline.py
"""
معالج الوضع المضمن (Inline Mode)
"""
from aiogram import Router, types
from aiogram.types import InlineQueryResultArticle, InputTextMessageContent
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.services.youtube_search import YouTubeSearchService
from app.utils.formatting import format_duration

router = Router()
search_service = YouTubeSearchService()

@router.inline_query()
async def inline_search(inline_query: types.InlineQuery):
    """معالج البحث المضمن"""
    query = inline_query.query.strip()
    
    if not query:
        # عرض اقتراحات افتراضية
        results = [
            InlineQueryResultArticle(
                id="help",
                title="📖 كيفية الاستخدام",
                description="اكتب اسم الفيديو أو الأغنية للبحث",
                input_message_content=InputTextMessageContent(
                    message_text="🔍 ابحث عن الفيديوهات والأغاني باستخدام الوضع المضمن!\n\nاكتب @اسم_البوت متبوعاً بكلمة البحث"
                )
            )
        ]
        await inline_query.answer(results, cache_time=300)
        return
    
    try:
        # البحث عن الفيديوهات
        search_results = await search_service.search(query, max_results=20)
        
        results = []
        for i, video in enumerate(search_results):
            title = video.get(\'title\', \'بدون عنوان\')
            channel = video.get(\'channel\', \'غير معروف\')
            duration = format_duration(video.get(\'duration\', 0))
            video_id = video.get(\'id\', \'\')
            
            description = f"📺 {channel}"
            if duration:
                description += f" • ⏱ {duration}"
            
            # إنشاء لوحة أزرار للنتيجة
            builder = InlineKeyboardBuilder()
            builder.button(
                text="🎬 تنزيل فيديو", 
                callback_data=f"select_{video_id}_False"
            )
            builder.button(
                text="🎵 تنزيل صوت", 
                callback_data=f"select_{video_id}_True"
            )
            builder.adjust(2)
            
            result = InlineQueryResultArticle(
                id=str(i),
                title=title,
                description=description,
                input_message_content=InputTextMessageContent(
                    message_text=f"🎬 <b>{title}</b>\n\n📺 القناة: {channel}\n⏱ المدة: {duration}\n\n👆 اختر نوع التنزيل:"
                ),
                reply_markup=builder.as_markup()
            )
            results.append(result)
        
        await inline_query.answer(results, cache_time=300)
        
    except Exception as e:
        # في حالة الخطأ، عرض رسالة خطأ
        error_result = InlineQueryResultArticle(
            id="error",
            title="❌ خطأ في البحث",
            description=str(e),
            input_message_content=InputTextMessageContent(
                message_text=f"❌ حدث خطأ في البحث: {str(e)}"
            )
        )
        await inline_query.answer([error_result], cache_time=10)


