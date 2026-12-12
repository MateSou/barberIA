import os
import logging

from dotenv import load_dotenv

from telegram import Update

from telegram.constants import ChatAction

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from telegram_bot.cliente_api import (
    enviar_mensagem,
    reiniciar_conversa
)


load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logging.getLogger("httpx").setLevel(logging.WARNING)

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    usuario = update.effective_user

    await update.message.reply_text(
        f"Olá, {usuario.first_name}! 👋\n\n"
        "Sou o BarberIA, seu assistente virtual.\n\n"
        "Posso ajudá-lo a:\n"
        "✂️ Consultar serviços e preços\n"
        "💈 Conhecer nossos profissionais\n"
        "🕒 Consultar horários disponíveis\n"
        "📅 Realizar agendamentos\n\n"
        "Como posso ajudá-lo?"
    )


async def limpar(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    usuario = update.effective_user

    resultado = await reiniciar_conversa(
        telegram_id=usuario.id,
        nome=usuario.full_name
    )

    if resultado.get("sucesso"):

        await update.message.reply_text(
            "Conversa reiniciada! Como posso ajudá-lo?"
        )

    else:

        await update.message.reply_text(
            resultado.get(
                "erro",
                "Não foi possível reiniciar a conversa."
            )
        )



async def ajuda(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "Você pode conversar comigo naturalmente.\n\n"
        "Exemplos de perguntas:\n\n"
        "• Quanto custa um degradê?\n"
        "• Quais serviços vocês oferecem?\n"
        "• Qual é o horário de funcionamento?\n"
        "• Quem realiza cortes de cabelo?\n"
        "• Quero marcar um horário para sexta-feira.\n\n"
        "Comandos disponíveis:\n"
        "/start - Apresentação\n"
        "/ajuda - Exibir ajuda\n"
        "/limpar - Reiniciar conversa"
    )


async def receber_mensagem(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    usuario = update.effective_user

    mensagem = update.message.text

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    resultado = await enviar_mensagem(
        telegram_id=usuario.id,
        nome=usuario.full_name,
        mensagem=mensagem
    )

    if resultado.get("sucesso"):

        resposta = resultado["resposta"]

    else:

        resposta = resultado.get(
            "erro",
            "Não foi possível processar sua mensagem."
        )

    for inicio in range(0, len(resposta), 4000):

        await update.message.reply_text(
            resposta[inicio:inicio + 4000]
        )



def main():

    if not TOKEN:

        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN não configurado."
        )

    application = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("ajuda", ajuda)
    )

    application.add_handler(
        CommandHandler("limpar", limpar)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT
            & ~filters.COMMAND
            & filters.ChatType.PRIVATE,
            receber_mensagem
        )
    )

    print("BarberIA iniciado!")

    application.run_polling()


if __name__ == "__main__":
    main()