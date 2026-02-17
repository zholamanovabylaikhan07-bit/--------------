from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import db

BOT_TOKEN = "8252668623:AAHmA4TlzZvasOWdGlQrGU4lDo9zMFBpbeg"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Берем список из базы
    pending_vacancies = db.get_pending()
    
    if not pending_vacancies:
        await update.message.reply_text("Нет новых вакансий на проверку.")
        return

    keyboard = []
    for vac_id, vac_text, user_id in pending_vacancies:
        # Ограничим текст кнопки, чтобы она не была огромной
        short_text = (vac_text[:30] + '..') if len(vac_text) > 30 else vac_text
        # В callback_data пишем "approve_ID"
        keyboard.append([InlineKeyboardButton(f"ID {vac_id}: {short_text}", callback_data=f"approve_{vac_id}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Выберите вакансию для одобрения:", reply_markup=reply_markup)

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Исправляем ошибку парсинга ID
    data = query.data
    if data.startswith("approve_"):
        vacancy_id = int(data.split("_")[1])
        result = db.approve(vacancy_id)

        if result is None:
            await query.edit_message_text("❌ Вакансия не найдена или уже одобрена.")
            return

        text, user_id = result
        await query.edit_message_text(f"✅ Вакансия №{vacancy_id} подтверждена!\n\nТекст: {text}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    print("ADMIN BOT STARTED")
    app.run_polling()