# Leonardo Telegram Image Bot

Telegram bot that receives a text message, sends the prompt to Leonardo AI, and replies with the generated image.

## Features

- `/start` command
- text message handler
- Leonardo API class for image generation
- sends the generated image back to the Telegram chat
- safe placeholder configuration for a public repository

## Project Files

- `bot.py` - Telegram bot
- `leonardo_api.py` - Leonardo API wrapper
- `config.py` - tokens, model ID, and settings
- `tests/test_leonardo_api.py` - mock-based test

## Setup

1. Install dependencies:
   - `pip install -r requirements.txt`
2. Put your Telegram bot token into `config.py` or set the `TELEGRAM_BOT_TOKEN` environment variable.
3. Put your Leonardo API key into `config.py` or set the `LEONARDO_API_KEY` environment variable.
4. Run the bot:
   - `python bot.py`

## How It Works

1. The user sends a text message to the Telegram bot.
2. The message handler creates a `LeonardoAPI` object.
3. The bot sends the prompt to Leonardo AI.
4. The bot waits for the generated image.
5. The bot sends the image back to the user.
