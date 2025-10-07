import asyncio
import logging
import traceback
from functools import partial
from playwright_stealth import stealth_sync
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from ai_web_handler import interact_with_ai, set_up_browser
import os
from dotenv import load_dotenv

load_dotenv('.env')

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot Token（替换为你的）
BOT_TOKEN = os.getenv("bot_token")

# AI 网页 URL（替换为实际）
AI_URL = os.getenv("x_url")

# 用户数据目录
USER_DATA_DIR = os.path.abspath("./stock_ai_auth_data")  # 确保路径绝对化


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ /start 命令：欢迎消息 """
    await update.message.reply_text("嗨！发送消息给我，我会用 AI 帮你回复。")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE, page) -> None:
    """ 处理用户消息：调用 AI 并回复 """
    user_message = update.message.text
    chat_id = update.effective_chat.id

    # 发送“思考中”消息
    processing_msg = await update.message.reply_text("正在咨询 AI，请稍等...")

    try:
        # 调用 Playwright 交互 AI，传递用户数据目录
        ai_reply = await interact_with_ai(page, user_message)
        if not ai_reply:
            ai_reply = "抱歉，AI 没有回复。请重试！"
        logger.info(f"AI 回复: {ai_reply.__dict__}")
        rsp_text = f"""当前价格: {ai_reply.current_price}
当前时间: {ai_reply.current_time}
情绪得分: {ai_reply.sentiment_score}
关键事件: {', '.join(ai_reply.key_events)}
技术指标:
50日SMA: {ai_reply.technical_indicators.day_50_SMA if ai_reply.technical_indicators else 'N/A'}
200日SMA: {ai_reply.technical_indicators.day_200_SMA if ai_reply.technical_indicators else 'N/A'}
RSI(14日): {ai_reply.technical_indicators.RSI_14_day if ai_reply.technical_indicators else 'N/A'}
交易建议: {ai_reply.trading_signal}
综合理由: {ai_reply.comprehensive_reasoning}
"""
        # 编辑消息为 AI 回复
        await processing_msg.edit_text(rsp_text)
    except Exception as e:
        logger.error(f"AI 交互错误: {traceback.format_exc()}")
        await processing_msg.edit_text("抱歉，AI 咨询出错了，一次只查询一只股票，请重试。")


async def main() -> None:
    playwright, browser = await set_up_browser(USER_DATA_DIR)
    page = browser.pages[0] if browser.pages else await browser.new_page()
    stealth_sync(page)  # 应用 stealth 设置，防止被检测为自动化浏览器
    await page.goto(AI_URL)
    """ 启动 Bot """
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    # 命令处理器
    app.add_handler(CommandHandler("start", start))

    # 消息处理器（过滤文本消息）
    app.add_handler(MessageHandler(filters.ALL, partial(handle_message, page=page)))

    # 异步运行：初始化、启动 polling、监听更新
    async with app:
        await app.start()
        await app.updater.start_polling()  # 开始异步轮询新消息

        # 这里可以添加其他异步任务，例如：
        # await asyncio.sleep(60)  # 运行 60 秒后停止
        print("Bot 正在异步监听新消息... 按 Ctrl+C 停止。")

        # 等待停止信号（或手动 await application.stop()）
        try:
            await asyncio.Future()  # 无限等待
        except KeyboardInterrupt:
            pass
        finally:
            await app.updater.stop()
            await app.stop()


if __name__ == "__main__":
    asyncio.run(main())
