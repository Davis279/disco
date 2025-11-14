from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "8571725309:AAF0ApaTyW7eryNglgEKA_4DnW7h0VTUrpA"
ADMIN_ID = 1488967403  # your Telegram user ID
CHANNEL_LINK = "https://t.me/+EJE0vF-ADuBhN2Q9"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📘 Course 1", callback_data="course1")],
        [InlineKeyboardButton("📗 Course 2", callback_data="course2")]
    ]
    await update.message.reply_text("🎓 Choose a course 👇", reply_markup=InlineKeyboardMarkup(keyboard))


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # User chooses a course
    if query.data in ["course1", "course2"]:
        await query.edit_message_text(
            "💳 Please pay to KBZPay 09xxxxxxx and send your screenshot here."
        )
        context.user_data["expect_screenshot"] = True


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):

    # User didn't choose a course → ignore
    if "expect_screenshot" not in context.user_data:
        return

    photo = update.message.photo[-1]
    file_id = photo.file_id

    user = update.effective_user
    caption = f"📸 Payment screenshot from @{user.username or user.id}"

    # Admin approval buttons
    keyboard = [
        [InlineKeyboardButton("✅ Accept", callback_data=f"accept_{user.id}")],
        [InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user.id}")]
    ]

    # Send screenshot to Admin
    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=file_id,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    await update.message.reply_text("🕐 Sent to admin for approval. Please wait.")
    context.user_data["expect_screenshot"] = False


async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data.startswith("accept_"):
        user_id = int(data.split("_")[1])

        # Send course link to user
        await context.bot.send_message(
            chat_id=user_id,
            text=f"🎉 Payment verified!\nHere is your course link:\n{CHANNEL_LINK}"
        )

        await query.edit_message_caption("✅ Approved and link sent to user.")

    elif data.startswith("reject_"):
        user_id = int(data.split("_")[1])

        # Send rejection message
        await context.bot.send_message(
            chat_id=user_id,
            text="❌ Sorry, your payment was rejected."
        )

        await query.edit_message_caption("❌ Rejected.")


def main():
    app = Application.builder().token(TOKEN).build()

    # HANDLER ORDER FIX 🔥
    app.add_handler(CommandHandler("start", start))

    # 1️⃣ Admin Accept/Reject must come FIRST
    app.add_handler(CallbackQueryHandler(admin_action, pattern="^(accept_|reject_).*"))

    # 2️⃣ User course selection
    app.add_handler(CallbackQueryHandler(button))

    # 3️⃣ Screenshot / photo handler
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    app.run_polling()


if __name__ == "__main__":
    main()
