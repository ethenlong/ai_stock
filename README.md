# ai_stock
get stock advice from x ai in minimal cost, you can ask the ai in x and response in telegram bot.

# Installation
```bash
pip install -r requirements.txt
export bot_token="your_telegram_bot_token"
export x_url = "https://x.com/i/grok/"
export headless_browser=False # or True
python main.py
```

# Create a telegram bot
1. Go to Telegram and search for the "BotFather" bot.
2. Start a chat with BotFather and use the /newbot command to create a new bot.
3. Follow the prompts to set a name and username for your bot.
4. Once your bot is created, you will receive a token. Save this token, as you will need it to access the Telegram Bot API.
5. You can customize your bot's settings using other commands provided by BotFather, such as /setdescription, /setabouttext, and /setuserpic.
6. To start using your bot, search for its username in Telegram and start a chat with it.

# Usage
1. Login into x.com at the first running time, it will create user data in the current directory.
2. Start a chat with your bot in Telegram and send a message like "Tesla" or "特斯拉"
3. The bot will reply with stock advice from x ai.
4. if you need to run this bot in None-GUI server, set the environment variable headless_browser=True

