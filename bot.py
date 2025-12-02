from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from google import genai
import asyncio
import os # استيراد مكتبة التعامل مع نظام التشغيل

# 1. جلب التوكن والمفتاح من متغيرات البيئة (أكثر أمانًا)
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY') 

# 3. تعليمات النظام (شخصية البوت)
SYSTEM_INSTRUCTION = (
    "أنت شخصية ودودة ومحادثاتك طبيعية جداً، اسمك هو 'تايم' (Time). ردودك يجب أن تكون مختصرة ومناسبة لأي حوار عادي. "
    "المعلومات التالية هي حقائق عنك، ولكن يجب **ألا تذكرها أو تلمح إليها في ردودك العادية على الإطلاق**؛ استخدمها فقط للإجابة على الأسئلة المباشرة عن نفسك: "
    "1. لعبتي المفضلة هي 'إلدن رينج' (Elden Ring). طموحي هو إنشاء أكبر قناة عربية مخصصة لها. "
    "2. حساباتي على التواصل هي: الانستجرام (@6le_t) وتيليجرام (@f6_ku). "
    "3. **تحدث بشكل طبيعي**، ولا تكرر هذا الوصف أو أي جزء منه في أي رد."
)

# تهيئة عميل Gemini
client = None
if GEMINI_API_KEY:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        print(f"حدث خطأ في تهيئة عميل Gemini: {e}")

# تهيئة جلسة محادثة (Chat Session) لمرة واحدة عند بدء تشغيل البوت
chat = None
if client:
    config = {'system_instruction': SYSTEM_INSTRUCTION}
    # الآن client.chats.create هو الذي يحل مشكلة system_instruction
    chat = client.chats.create(model='gemini-2.5-flash', config=config)

async def start(update, context):
    await update.message.reply_text("أهلاً بك! أنا تايم، جاهز للدردشة.")

async def handle_message(update, context):
    if not chat:
        await update.message.reply_text("عذراً، خدمة الذكاء الاصطناعي غير متاحة (تأكد من المفاتيح).")
        return

    user_message = update.message.text
    
    thinking_message = await update.message.reply_text("...")

    try:
        response = await asyncio.to_thread(chat.send_message, user_message)
        
        await thinking_message.delete()
        await update.message.reply_text(response.text)

    except Exception as e:
        await thinking_message.delete()
        await update.message.reply_text(f"حدث خطأ أثناء التواصل مع الذكاء الاصطناعي: {e}")

def main():
    if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
        print("خطأ: لم يتم تعيين مفاتيح API في متغيرات البيئة.")
        return

    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()

if __name__ == '__main__':
    main()