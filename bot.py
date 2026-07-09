from telebot import TeleBot

from config import (
    IMAGE_HEIGHT,
    IMAGE_WIDTH,
    LEONARDO_API_KEY,
    LEONARDO_MODEL_ID,
    POLL_INTERVAL_SECONDS,
    POLL_TIMEOUT_SECONDS,
    REQUEST_TIMEOUT_SECONDS,
    TELEGRAM_BOT_TOKEN,
)
from leonardo_api import LeonardoAPI, LeonardoAPIError


bot = TeleBot(TELEGRAM_BOT_TOKEN)


def validate_config():
    if TELEGRAM_BOT_TOKEN == "123456:PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE":
        raise ValueError("Set your Telegram bot token in config.py or environment variables.")
    if LEONARDO_API_KEY == "PASTE_YOUR_LEONARDO_API_KEY_HERE":
        raise ValueError("Set your Leonardo API key in config.py or environment variables.")


@bot.message_handler(commands=["start"])
def start_command(message):
    bot.send_message(
        message.chat.id,
        "Hello. Send me a text prompt, and I will generate an image for you.",
    )


@bot.message_handler(func=lambda message: bool(message.text and message.text.strip()))
def generate_image_from_message(message):
    prompt = message.text.strip()
    bot.send_message(message.chat.id, "Generating your image. Please wait...")

    try:
        api = LeonardoAPI(
            api_key=LEONARDO_API_KEY,
            model_id=LEONARDO_MODEL_ID,
            width=IMAGE_WIDTH,
            height=IMAGE_HEIGHT,
            request_timeout=REQUEST_TIMEOUT_SECONDS,
            poll_interval=POLL_INTERVAL_SECONDS,
            poll_timeout=POLL_TIMEOUT_SECONDS,
        )
        image_stream = api.generate_image(prompt, filename="generated_image.jpg")
        bot.send_photo(message.chat.id, image_stream, caption=f"Prompt: {prompt}")
    except ValueError:
        bot.send_message(message.chat.id, "Send a non-empty text prompt.")
    except LeonardoAPIError as error:
        bot.send_message(message.chat.id, f"Could not generate the image: {error}")
    except Exception:
        bot.send_message(
            message.chat.id,
            "An unexpected error occurred while generating the image.",
        )


if __name__ == "__main__":
    validate_config()
    bot.infinity_polling()
