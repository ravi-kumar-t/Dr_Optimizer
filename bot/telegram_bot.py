import os
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)

from utils.file_parser import extract_text
from ai.resume_analyzer import analyze_resume
from ai.resume_improver import improve_resume
from utils.resume_generator import create_docx, create_pdf, create_txt


BOT_TOKEN = os.getenv("BOT_TOKEN")

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

user_files = {}


# START COMMAND
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [InlineKeyboardButton("📄 Upload Resume", callback_data="upload_resume")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🚀 *DrOptimizer AI*\n\n"
        "1️⃣ Upload Resume\n"
        "2️⃣ Upload Job Description\n"
        "3️⃣ Get AI Score + Optimized Resume\n\n"
        "👇 Click below to begin:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )


# BUTTON HANDLER
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "upload_resume":

        await query.message.reply_text(
            "📄 Please send your *Resume* (PDF/DOCX/TXT).",
            parse_mode="Markdown"
        )

    elif data in ["DOCX", "PDF", "TXT"]:

        await send_resume_file(query, context, data)


# HANDLE DOCUMENT UPLOAD
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.message.from_user.id
    document = update.message.document

    file = await context.bot.get_file(document.file_id)
    file_path = os.path.join(UPLOAD_FOLDER, document.file_name)

    await file.download_to_drive(file_path)

    if user_id not in user_files:
        user_files[user_id] = {}

    # FIRST FILE = RESUME
    if "resume" not in user_files[user_id]:

        user_files[user_id]["resume"] = file_path

        await update.message.reply_text(
            f"✅ Resume received: {document.file_name}\n\nNow send the *Job Description*.",
            parse_mode="Markdown"
        )

    else:

        user_files[user_id]["jd"] = file_path

        await update.message.reply_text(
            f"✅ Job Description received: {document.file_name}\n\n🔍 Analyzing..."
        )

        resume_path = user_files[user_id]["resume"]
        jd_path = user_files[user_id]["jd"]

        resume_text = extract_text(resume_path)
        jd_text = extract_text(jd_path)

        print("\n=========== RESUME TEXT ===========")
        print(resume_text[:500])

        print("\n=========== JD TEXT ===========")
        print(jd_text[:500])

        # AI ANALYSIS
        analysis = analyze_resume(resume_text, jd_text)

        await update.message.reply_text(analysis)

        try:

            match = re.search(r'(\d+)\s*/\s*10', analysis)

            if match:

                score = int(match.group(1))
                print("Detected Score:", score)

                if score < 6:

                    await update.message.reply_text(
                        "⚠️ Score is low.\n\nGenerating optimized resume..."
                    )

                    improved_resume = improve_resume(resume_text, jd_text)
                    context.user_data["improved_resume"] = improved_resume

                    keyboard = [
                        [
                            InlineKeyboardButton("DOCX", callback_data="DOCX"),
                            InlineKeyboardButton("PDF", callback_data="PDF"),
                            InlineKeyboardButton("TXT", callback_data="TXT")
                        ]
                    ]

                    reply_markup = InlineKeyboardMarkup(keyboard)

                    await update.message.reply_text(
                        "📄 Choose format for the optimized resume:",
                        reply_markup=reply_markup
                    )

                else:

                    await update.message.reply_text(
                        "🎉 Great! Your resume already matches the job description well."
                    )

        except Exception as e:
            print("Score parsing error:", e)

        user_files[user_id] = {}

        # Show start button again
        keyboard = [
            [InlineKeyboardButton("📄 Upload Another Resume", callback_data="upload_resume")]
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "Want to analyze another resume?",
            reply_markup=reply_markup
        )


# SEND FILE
async def send_resume_file(query, context, format_choice):

    resume_text = context.user_data.get("improved_resume")

    if not resume_text:
        await query.message.reply_text("No resume available.")
        return

    if format_choice == "DOCX":
        file_path = create_docx(resume_text)

    elif format_choice == "PDF":
        file_path = create_pdf(resume_text)

    else:
        file_path = create_txt(resume_text)

    await query.message.reply_document(
        document=open(file_path, "rb"),
        filename=os.path.basename(file_path),
        caption="✅ Your optimized resume is ready!"
    )

    context.user_data.clear()


def main():

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    print("Bot running...")

    app.run_polling()


if __name__ == "__main__":
    main()