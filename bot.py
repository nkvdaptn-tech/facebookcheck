import os
import re
import asyncio
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from facebook import allowed, inspect, format_result

async def start(update, context):
    await update.message.reply_text('Gửi link Facebook Reel/video công khai để kiểm tra. Tối đa 10 link mỗi tin nhắn.')

async def handle(update, context):
    urls = list(dict.fromkeys(u.rstrip('.,;!?)]') for u in re.findall(r'https://[^\s<>]+', update.message.text or '') if allowed(u.rstrip('.,;!?)]'))))
    if not urls:
        await update.message.reply_text('Vui lòng gửi link Facebook HTTPS hợp lệ.')
        return
    await update.message.reply_text(f'Đang kiểm tra {min(len(urls),10)} link...')
    for i, url in enumerate(urls[:10],1):
        try:
            data = await asyncio.to_thread(inspect,url)
            result = format_result(data)
        except Exception:
            result = '⚠️ Không truy xuất được link này.'
        await update.message.reply_text(f'[{i}/{min(len(urls),10)}]\n{result}')
        await asyncio.sleep(1)

if __name__ == '__main__':
    token = os.environ.get('BOT_TOKEN')
    if not token: raise SystemExit('Thiếu biến môi trường BOT_TOKEN')
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler('start',start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle))
    app.run_polling()
