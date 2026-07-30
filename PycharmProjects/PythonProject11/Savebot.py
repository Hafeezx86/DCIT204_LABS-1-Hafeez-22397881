import os
import telebot
import sqlite3

API_KEY = '8904413896:AAEGXKcNpY_bVaLUu6PVM-z0p03VxPyBfA8'
bot = telebot.TeleBot(API_KEY)

#--Database Setup--
DB_PATH = 'savebot.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS savings (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            total_saved REAL DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

init_db()

#--Handlers--
@bot.message_handler(commands=['greet'])
def handle_greet(message):
    bot.reply_to(message, "Hey! It's SaveBot.")

@bot.message_handler(commands=['hello'])
def handle_hello(message):
    bot.send_message(message.chat.id, "Hello")

@bot.message_handler(commands=['save'])
def handle_save(message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    # Expecting: /save 50
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /save <amount>\nExample: /save 50")
        return

    try:
        amount = float(parts[1])
        if amount <= 0:
            raise ValueError
    except ValueError:
        bot.reply_to(message, "Please enter a valid positive number. Example: /save 50")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT total_saved FROM savings WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()

    if row is None:
        cursor.execute(
            'INSERT INTO savings (user_id, username, total_saved) VALUES (?, ?, ?)',
            (user_id, username, amount)
        )
        new_total = amount
    else:
        new_total = row[0] + amount
        cursor.execute(
            'UPDATE savings SET total_saved = ?, username = ? WHERE user_id = ?',
            (new_total, username, user_id)
        )

    conn.commit()
    conn.close()

    bot.reply_to(message, f"Saved GHS {amount:.2f}. Your total savings: GHS {new_total:.2f}")

@bot.message_handler(commands=['balance'])
def handle_balance(message):
    user_id = message.from_user.id

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT total_saved FROM savings WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()

    total = row[0] if row else 0
    bot.reply_to(message, f"Your total savings: GHS {total:.2f}")

bot.polling()