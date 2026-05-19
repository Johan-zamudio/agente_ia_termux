import os
import telebot

# Replace with your bot's token
bot_token = 'YOUR_BOT_TOKEN'
bot = telebot.TeleBot(bot_token)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Bienvenido al bot Telegram")

bot.polling()