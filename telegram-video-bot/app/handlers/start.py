# app/handlers/start.py
"""
معالج أمر /start
"""
from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(CommandStart())
async def start_command(message: types.Message):
    """معالج أمر /start"""
    welcome_text = """
🎬 <b>مرحباً بك في بوت تنزيل الفيديوهات!</b>

يمكنني مساعدتك في تنزيل الفيديوهات من:
• يوتيوب 📺
• تويتر/X 🐦
• فيسبوك 📘
• إنستغرام 📸
• تيك توك 🎵
• ريديت 🔴
• والعديد من المنصات الأخرى!

<b>الأوامر المتاحة:</b>
/help - عرض المساعدة التفصيلية
/url <رابط> - تنزيل مباشر من رابط
/q <نص البحث> - البحث عن فيديو
/audio <رابط أو بحث> - تنزيل صوت MP3

<b>طرق الاستخدام:</b>
1️⃣ أرسل رابط الفيديو مباشرة
2️⃣ ابحث بالكلمات المفتاحية
3️⃣ استخدم الوضع المضمن: @اسم_البوت + كلمة البحث

⚖️ <i>يرجى الالتزام بحقوق النشر وشروط استخدام المنصات</i>
    """
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📖 المساعدة", callback_data="help")
    builder.button(text="🔍 بحث سريع", switch_inline_query_current_chat="")
    builder.adjust(2)
    
    await message.answer(
        welcome_text,
        reply_markup=builder.as_markup()
    )


