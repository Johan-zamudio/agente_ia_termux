import telebot

# Configura el bot
bot = telebot.TeleBot('TU_TOKEN_TELEGRAM')

# Función para manejar mensajes
@bot.message_handler(func=lambda m: True)
def handle_message(message):
    bot.reply_to(message, '¡Hola! Soy tu bot de Telegram.')

# Inicia el bot
bot.polling()