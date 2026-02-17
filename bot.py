from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import db

# Настройки
TOKEN = "8532873137:AAECEWp65m96HjojYap2iAbVPm74Fn06gLw"
CHANNEL = "@RabotaAstanaAbl"
ADMIN_ID = 5454116724
KASPI_LINK = "https://pay.kaspi.kz/pay/yooxjjc8"
PRICE = 2000

VACANCY_TEMPLATE = """👨‍💻 Должность:

📝 Описание работы:

📍 Локация:

💰 Зарплата:

🕒 График:

📌 Требования:

📞 Контакты:
"""

# ---------- /start ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("➕ Новая вакансия", callback_data="new")]]
    await update.message.reply_text(
        "Привет! Нажмите кнопку для создания вакансии",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ---------- кнопки ----------
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Нажать "Новая вакансия"
    if query.data == "new":
        context.user_data.clear()
        context.user_data["wait_vacancy"] = True
        await query.message.reply_text("Пожалуйста, заполните данные по шаблону:\n\n" + VACANCY_TEMPLATE)

    # Нажать "Опубликовать" (после ввода текста)
    elif query.data == "publish":
        keyboard = [
            [InlineKeyboardButton("💳 Оплатить Kaspi", url=KASPI_LINK)],
            [InlineKeyboardButton("✅ Я оплатил", callback_data="paid")]
        ]
        await query.message.reply_text(
            f"Стоимость размещения: {PRICE}₸\n\nОплатите по ссылке выше и нажмите кнопку 'Я оплатил'",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    # Пользователь нажал "Я оплатил"
    elif query.data == "paid":
        text_vac = context.user_data.get("vacancy")
        user_id = query.from_user.id
        
        if not text_vac:
            await query.message.reply_text("Ошибка: текст вакансии потерян. Попробуйте создать заново.")
            return

        # ИСПРАВЛЕНО: Теперь передаем текст, ID и статус
        vacancy_id = db.add_vacancy(text_vac, user_id, status="pending")

        # Сохраняем во временную память бота для админа
        context.bot_data["pending"] = {"id": vacancy_id, "text": text_vac, "user": user_id}

        # Отправляем уведомление админу
        admin_keyboard = [
            [InlineKeyboardButton("✅ Подтвердить", callback_data="confirm")],
            [InlineKeyboardButton("❌ Отклонить", callback_data="cancel")]
        ]
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"🆕 НОВАЯ ЗАЯВКА (ID: {vacancy_id}):\n\n{text_vac}",
            reply_markup=InlineKeyboardMarkup(admin_keyboard)
        )

        await query.message.reply_text("✅ Ваша заявка и оплата отправлены на проверку админу. Ожидайте публикации.")

    # Админ нажал "Подтвердить"
    elif query.data == "confirm":
        data = context.bot_data.get("pending")
        if not data:
            await query.message.reply_text("Данные заявки устарели.")
            return

        try:
            # Пытаемся отправить
            print(f"Попытка отправки в канал {CHANNEL}...")
            await context.bot.send_message(
                chat_id=CHANNEL,
                text=f"💼 НОВАЯ ВАКАНСИЯ\n\n{data['text']}"
            )
            print("Успешно отправлено в канал!")
            
            await query.edit_message_text(f"✅ Опубликовано в {CHANNEL}")
            
            # Уведомляем пользователя
            await context.bot.send_message(chat_id=data['user'], text="✅ Ваша вакансия опубликована!")

        except Exception as e:
            # Если будет ошибка (нет прав, неверный ID), она выведется в терминал
            print(f"ОШИБКА ПРИ ПУБЛИКАЦИИ: {e}")
            await query.message.reply_text(f"❌ Ошибка публикации: {e}")

        context.bot_data["pending"] = None

    # Админ нажал "Отклонить"
    elif query.data == "cancel":
        data = context.bot_data.get("pending")
        if data:
            try:
                await context.bot.send_message(
                    chat_id=data["user"],
                    text="❌ Ваша вакансия была отклонена администратором."
                )
            except:
                pass
        
        await query.edit_message_text("❌ Вакансия отклонена.")
        context.bot_data["pending"] = None

# ---------- обработка ввода текста ----------
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("wait_vacancy"):
        user_text = update.message.text
        context.user_data["vacancy"] = user_text
        context.user_data["wait_vacancy"] = False

        keyboard = [[InlineKeyboardButton("🚀 Опубликовать", callback_data="publish")]]
        await update.message.reply_text(
            f"Ваше объявление:\n\n{user_text}\n\nВсе верно?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ---------- запуск ----------
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("--- ОСНОВНОЙ БОТ ЗАПУЩЕН ---")
    app.run_polling()