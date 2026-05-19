import telebot

bot = telebot.TeleBot('TU_TOKEN_TELEGRAM')

@bot.message_handler(func=lambda m: True)
def echo(message):
    bot.reply_to(message, message.text)

bot.polling()