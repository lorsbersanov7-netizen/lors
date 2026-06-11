import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
import psycopg2
from datetime import date

TOKEN = "8797374861:AAEFWEQ6_JIFirobn_eaIUWsOtcxpXolQyI"
bot = telebot.TeleBot(TOKEN)

conn = psycopg2.connect(
    host="localhost",
    database="mood_bot",
    user="postgres",
    password="1234"
)

def menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➕", "📊")
    kb.add("📜", "🗑")
    return kb

@bot.message_handler(commands=['start'])
def start(m):
    bot.send_message(m.chat.id, "Трекер", reply_markup=menu())

@bot.message_handler(func=lambda m: m.text == "➕")
def ask_mood(m):
    bot.send_message(m.chat.id, "Настроение (1-5):")
    bot.register_next_step_handler(m, get_work)

def get_work(m):
    mood = int(m.text)
    bot.send_message(m.chat.id, "Часы работы:")
    bot.register_next_step_handler(m, lambda x: get_sleep(x, mood))

def get_sleep(m, mood):
    work = float(m.text)
    bot.send_message(m.chat.id, "Часы сна:")
    bot.register_next_step_handler(m, lambda x: save(x, mood, work))

def save(m, mood, work):
    sleep = float(m.text)
    cur = conn.cursor()
    cur.execute("INSERT INTO entries (user_id, date, mood, work, sleep) VALUES (%s, %s, %s, %s, %s) ON CONFLICT (user_id, date) DO UPDATE SET mood=%s, work=%s, sleep=%s",
                (m.chat.id, date.today(), mood, work, sleep, mood, work, sleep))
    conn.commit()
    bot.send_message(m.chat.id, "✅", reply_markup=menu())

@bot.message_handler(func=lambda m: m.text == "📊")
def stats(m):
    cur = conn.cursor()
    cur.execute("SELECT mood, work, sleep FROM entries WHERE user_id=%s ORDER BY date DESC LIMIT 7", (m.chat.id,))
    rows = cur.fetchall()
    if not rows:
        bot.send_message(m.chat.id, "Нет данных")
        return
    avg_mood = sum(r[0] for r in rows)/len(rows)
    avg_work = sum(r[1] for r in rows)/len(rows)
    avg_sleep = sum(r[2] for r in rows)/len(rows)
    bot.send_message(m.chat.id, f"За неделю:\nНастроение: {avg_mood:.1f}/5\nРабота: {avg_work:.1f}ч\nСон: {avg_sleep:.1f}ч")

@bot.message_handler(func=lambda m: m.text == "📜")
def history(m):
    cur = conn.cursor()
    cur.execute("SELECT date, mood, work, sleep FROM entries WHERE user_id=%s ORDER BY date DESC LIMIT 10", (m.chat.id,))
    rows = cur.fetchall()
    if not rows:
        bot.send_message(m.chat.id, "Нет записей")
        return
    text = ""
    for r in rows:
        text += f"{r[0]}: {r[1]} {r[2]}ч {r[3]}ч\n"
    bot.send_message(m.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "🗑")
def clear(m):
    cur = conn.cursor()
    cur.execute("DELETE FROM entries WHERE user_id=%s", (m.chat.id,))
    conn.commit()
    bot.send_message(m.chat.id, "Удалено", reply_markup=menu())

bot.infinity_polling() 