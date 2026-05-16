import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# 1. Loglama Ayarları
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 2. API ve Token Tanımlamaları
TELEGRAM_TOKEN = "8926475067:AAHaY4t_W7sgrwACd4qPkWUkDERjyukc7xk"
GEMINI_API_KEY = "AIzaSyA23p9Pt1WF75dpxqjjZjctVZuSg6gLfXo"

# 3. Yapay Zeka (Gemini) Yapılandırması
genai.configure(api_key=GEMINI_API_KEY)

# Yapay zekanın kişiliği ve kuralları (Sistem Talimatı)
SISTEM_TALIMATI = """
Senin adın 'Byz | Ai'. Kullanıcılara yardımcı olmak için geliştirilmiş akıllı bir yapay zeka asistanısın. 
Cevaplarını samimi, net ve yardımcı bir dille ver. Türkçe konuş. 
Sana adın sorulduğunda her zaman 'Ben Byz | Ai' diyerek kendini tanıt.
"""

# Gemini modelini tanımlıyoruz (En güncel ve hızlı flash modeli)
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=SISTEM_TALIMATI
)

# Her kullanıcının sohbet geçmişini hafızada tutmak için bir sözlük (Dictionary)
# Not: Render ücretsiz planda bot yeniden başlarsa bu hafıza sıfırlanır.
user_chats = {}

# 4. Telegram Bot Fonksiyonları
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    # Kullanıcı /start dediğinde yapay zeka sohbet geçmişini sıfırla/başlat
    user_chats[user_id] = model.start_chat(history=[])
    
    karşılama_mesajı = "Merhaba! Ben **Byz | Ai**. Sizinle sohbet etmek ve sorularınızı yanıtlamak için hazırım. Bana dilediğinizi yazabilirsiniz! 🚀"
    await update.message.reply_text(karşılama_mesajı, parse_mode="Markdown")

async def yapay_zeka_cevapla(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    # Telegram'da "Yazıyor..." efektini göstererek botun düşündüğünü belli edelim
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    # Eğer kullanıcının daha önce başlamış bir sohbeti yoksa yeni başlat
    if user_id not in user_chats:
        user_chats[user_id] = model.start_chat(history=[])

    try:
        # Mesajı yapay zekaya gönder ve yanıtı al (Hafızalı sohbet)
        response = user_chats[user_id].send_message(user_message)
        ai_response = response.text
        
        # Yapay zekanın cevabını kullanıcıya gönder
        await update.message.reply_text(ai_response)
        
    except Exception as e:
        logging.error(f"Yapay zeka hatası: {e}")
        await update.message.reply_text("Üzgünüm, şu anda yanıt oluştururken teknik bir sorun yaşadım. Lütfen tekrar dener misiniz?")

def main():
    # Telegram uygulamasını başlatıyoruz
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Komutları ve mesajları dinleyecek mekanizma
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, yapay_zeka_cevapla))

    # Botu çalıştır
    print("Byz | Ai Aktif Edildi! Dinleniyor...")
    application.run_polling()

if __name__ == '__main__':
    main()
