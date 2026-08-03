import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)

BOT_TOKEN = "8785789615:AAHxuVHCDLMH7g5yMUHvnALY4zlFtjSuzpw"


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    await update.message.reply_text(
        f"Բարև, {user_name}! 👋\n\n"
        f"Ուղարկիր ինձ TikTok-ի վիդեոյի հղումը, և ես այն կքաշեմ քեզ համար **առանց ջրանշանի**:"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if "tiktok.com" not in url:
        await update.message.reply_text("❌ Խնդրում եմ ուղարկել ճիշտ TikTok-ի հղում:")
        return

    status_msg = await update.message.reply_text("⏳ Վիդեոն ներբեռնվում է...")

    try:
        # TikWM API - TikTok վիդեոները քաշելու ամենաարագ ձևը
        api_url = f"https://www.tikwm.com/api/?url={url}"
        response = requests.get(api_url).json()

        if response.get("code") == 0:
            video_url = response["data"]["play"]  # Վիդեո առանց ջրանշանի
            caption_text = response["data"].get("title", "")

            await status_msg.edit_text("📤 Վիդեոն պատրաստ է, ուղարկում եմ...")
            
            # Ուղարկում ենք վիդեոն Telegram-ում
            await update.message.reply_video(
                video=video_url,
                caption=f"✨ {caption_text}\n\n@OmarVFX_bot" if caption_text else "✨ Ահա քո վիդեոն՝ առանց ջրանշանի!"
            )
            await status_msg.delete()
        else:
            await status_msg.edit_text("❌ Չհաջողվեց գտնել վիդեոն: Խնդրում եմ ստուգել հղումը:")

    except Exception as e:
        logging.error(f"Error: {e}")
        await status_msg.edit_text("❌ Ցավոք, սխալ տեղի ունեցավ:")


def main():
    print("🤖 Բոտը հաջողությամբ միացվեց...")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == '__main__':
    main()