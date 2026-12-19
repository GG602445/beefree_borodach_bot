import os
from pathlib import Path
from docx import Document
from openai import OpenAI
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

BASE = Path(__file__).parent

def read_docx(path: Path) -> str:
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

knowledge = "\n\n".join(read_docx(p) for p in sorted(BASE.rglob("*.docx")))
client = OpenAI(api_key=OPENAI_API_KEY)

async def respond(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if not message or not message.text:
        return
    bot = context.bot
    me = await bot.get_me()
    # Respond only to direct mentions or replies to the bot, to avoid interrupting chat.
    mentioned = f"@{me.username}" in message.text if me.username else False
    replied = bool(message.reply_to_message and message.reply_to_message.from_user and
                   message.reply_to_message.from_user.id == me.id)
    if not (mentioned or replied):
        return
    question = message.text.replace(f"@{me.username}", "").strip() if me.username else message.text.strip()
    if not question:
        return
    await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")
    result = client.responses.create(
        model=MODEL,
        instructions=(
            "Ты помощник digital-команды по бренду Befree. Отвечай на русском. "
            "Используй базу знаний ниже; не выдумывай факты и помечай гипотезы. "
            "Если данных в базе недостаточно, скажи об этом. Материалы перед публикацией "
            "должен проверить сотрудник.\n\nБАЗА ЗНАНИЙ:\n" + knowledge
        ),
        input=question,
    )
    answer = result.output_text.strip()
    await message.reply_text(answer[:4000] if answer else "Не получилось подготовить ответ.")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, respond))
app.run_webhook(
    listen="0.0.0.0",
    port=int(os.getenv("PORT", "10000")),
    url_path=BOT_TOKEN,
    webhook_url=os.environ["WEBHOOK_URL"].rstrip("/") + "/" + BOT_TOKEN,
    secret_token=os.getenv("TELEGRAM_WEBHOOK_SECRET"),
)

