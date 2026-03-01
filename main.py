import telebot
from telebot import types
import os
import yt_dlp

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = 123456789  # <-- O'Z TELEGRAM ID INGIZ

users = set()
broadcast_mode = False
download_count = 0

# ===== MENU =====
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🔎 Qidirish")
    markup.row("📊 Statistika", "📢 Admin")
    return markup

# ===== START =====
@bot.message_handler(commands=['start'])
def start(message):
    users.add(message.chat.id)
    bot.send_message(
        message.chat.id,
        "🎧 Musiqa botga xush kelibsiz!\n\nQo'shiq nomini yozing 🎵",
        reply_markup=main_menu()
    )

# ===== STATISTIKA =====
@bot.message_handler(func=lambda m: m.text == "📊 Statistika")
def statistics(message):
    if message.chat.id != ADMIN_ID:
        bot.send_message(message.chat.id, "❌ Faqat admin ko'ra oladi")
        return

    text = f"""
📊 BOT STATISTIKASI

👥 Foydalanuvchilar soni: {len(users)}
🎵 Yuklab olingan qo'shiqlar: {download_count}
"""
    bot.send_message(message.chat.id, text)

# ===== ADMIN PANEL =====
@bot.message_handler(func=lambda m: m.text == "📢 Admin")
def admin_panel(message):
    if message.chat.id != ADMIN_ID:
        bot.send_message(message.chat.id, "❌ Siz admin emassiz")
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("📤 Xabar yuborish")
    markup.row("⬅️ Orqaga")
    bot.send_message(message.chat.id, "⚙️ Admin panel", reply_markup=markup)

# ===== BROADCAST BOSHLASH =====
@bot.message_handler(func=lambda m: m.text == "📤 Xabar yuborish")
def broadcast_start(message):
    global broadcast_mode
    if message.chat.id == ADMIN_ID:
        broadcast_mode = True
        bot.send_message(message.chat.id, "✍️ Yuboriladigan xabarni yozing:")

# ===== ORQAGA =====
@bot.message_handler(func=lambda m: m.text == "⬅️ Orqaga")
def back(message):
    bot.send_message(message.chat.id, "🏠 Asosiy menyu", reply_markup=main_menu())

# ===== QIDIRISH =====
@bot.message_handler(func=lambda m: m.text == "🔎 Qidirish")
def ask_song(message):
    bot.send_message(message.chat.id, "🎵 Qo'shiq nomini yozing:")

# ===== BARCHA XABARLAR =====
@bot.message_handler(func=lambda m: True)
def handle_all(message):
    global broadcast_mode
    global download_count

    # Broadcast
    if broadcast_mode and message.chat.id == ADMIN_ID:
        broadcast_mode = False
        for user in users:
            try:
                bot.send_message(user, message.text)
            except:
                pass
        bot.send_message(message.chat.id, "✅ Xabar yuborildi", reply_markup=main_menu())
        return

    # Qidiruv
    query = message.text
    users.add(message.chat.id)

    bot.send_message(message.chat.id, "⏳ Qidirilmoqda...")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'song.%(ext)s',
        'quiet': True,
        'noplaylist': True,
        'default_search': 'ytsearch1:',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([query])

        with open("song.mp3", "rb") as audio:
            bot.send_audio(message.chat.id, audio)

        os.remove("song.mp3")
        download_count += 1

    except:
        bot.send_message(message.chat.id, "❌ Qo'shiq topilmadi yoki xatolik yuz berdi.")

# ===== RUN =====
bot.infinity_polling()
