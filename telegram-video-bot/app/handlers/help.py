# app/handlers/help.py
"""
معالج أمر /help ومعلومات المساعدة
"""
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(Command("help"))
async def help_command(message: types.Message):
    """معالج أمر /help"""
    await send_help_message(message)

@router.callback_query(F.data == "help")
async def help_callback(callback: types.CallbackQuery):
    """معالج زر المساعدة"""
    await send_help_message(callback.message, edit=True)
    await callback.answer()

async def send_help_message(message: types.Message, edit: bool = False):
    """إرسال رسالة المساعدة"""
    help_text = """
📚 <b>دليل الاستخدام التفصيلي</b>

<b>🔗 التنزيل بالرابط:</b>
• أرسل رابط الفيديو مباشرة
• أو استخدم: <code>/url https://example.com/video</code>

<b>🔍 البحث:</b>
• <code>/q اسم الفيديو</code> - البحث العادي
• <code>/audio اسم الأغنية</code> - بحث وتنزيل صوت
• البحث المضمن: <code>@اسم_البوت كلمة البحث</code>

<b>🎵 تنزيل الصوت:</b>
• يدعم معدلات بت مختلفة (128-320 kbps)
• تحويل تلقائي إلى MP3
• استخراج الصوت من أي فيديو

<b>🎬 تنزيل الفيديو:</b>
• جودات متعددة (360p - 4K)
• دمج الصوت والفيديو تلقائياً
• دعم صيغ MP4, MKV

<b>📱 المنصات المدعومة:</b>
• YouTube, YouTube Music
• Twitter/X, Facebook
• Instagram, TikTok
• Reddit, Vimeo
• Dailymotion, SoundCloud
• وأكثر من 1000 موقع آخر!

<b>⚡ ميزات متقدمة:</b>
• البحث في ترجمات الفيديو
• عرض تقدم التنزيل المباشر
• حساب الوقت المتبقي (ETA)
• ضغط الملفات الكبيرة تلقائياً

<b>⚠️ تنبيهات مهمة:</b>
• احترم حقوق النشر والملكية الفكرية
• لا تنزل محتوى محمي أو مدفوع
• الحد الأقصى لحجم الملف: 2GB
• يتم حذف الملفات تلقائياً بعد الإرسال

<b>🆘 حل المشاكل الشائعة:</b>
• "فيديو غير متاح" - قد يكون محظور في منطقتك
• "رابط غير مدعوم" - تأكد من صحة الرابط
• "ملف كبير جداً" - اختر جودة أقل

<b>📞 الدعم:</b>
إذا واجهت مشكلة، أرسل تفاصيل الخطأ مع الرابط المستخدم.
    """
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🏠 العودة للرئيسية", callback_data="start")
    builder.button(text="🔍 جرب البحث", switch_inline_query_current_chat="")
    builder.adjust(2)
    
    if edit:
        await message.edit_text(help_text, reply_markup=builder.as_markup())
    else:
        await message.answer(help_text, reply_markup=builder.as_markup())

@router.callback_query(F.data == "start")
async def back_to_start(callback: types.CallbackQuery):
    """العودة للرسالة الرئيسية"""
    from app.handlers.start import start_command
    await callback.message.delete()
    await start_command(callback.message)
    await callback.answer()


