from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from agente import AgenteIA
from config import CONFIG

agente = AgenteIA()

# ─────────────────────────────────────

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    texto = (
        "🤖 Agente IA Online\n\n"
        "Envíame una instrucción.\n\n"
        "Ejemplo:\n"
        "crea un script python"
    )

    await update.message.reply_text(texto)

# ─────────────────────────────────────

async def limpiar(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    agente.limpiar_historial()

    await update.message.reply_text(
        "🧹 Historial limpiado."
    )

# ─────────────────────────────────────

async def manejar_mensaje(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    instruccion = update.message.text

    mensaje = await update.message.reply_text(
        "🧠 Generando código..."
    )

    try:

        resultado = agente.ciclo_completo(
            instruccion
        )

        if not resultado["ok"]:

            await mensaje.edit_text(
                f"❌ {resultado['error']}"
            )

            return

        codigo = resultado["codigo"]

        ruta = resultado["ruta"]

        alertas = resultado["alertas"]

        texto = (
            f"✅ Script generado\n\n"
            f"📁 {ruta}\n\n"
        )

        if alertas:

            texto += "⚠ Alertas:\n"

            for alerta in alertas:
                texto += f"• {alerta}\n"

            texto += "\n"

        codigo_corto = codigo[:3500]

        texto += (
            f"```python\n"
            f"{codigo_corto}\n"
            f"```"
        )

        await mensaje.edit_text(
            texto,
        )

    except Exception as e:

        await mensaje.edit_text(
            f"❌ Error:\n{e}"
        )

# ─────────────────────────────────────

def iniciar_bot():

    app = (
        Application.builder()
        .token(CONFIG["telegram_token"])
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("limpiar", limpiar)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            manejar_mensaje
        )
    )

    print("🤖 BOT ONLINE")

    app.run_polling()
