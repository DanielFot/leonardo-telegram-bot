import os

from telebot import TeleBot

from config import (
    GENERATED_IMAGES_DIR,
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


def remove_file_if_exists(path):
    if path and os.path.exists(path):
        os.remove(path)


def delete_message_if_possible(chat_id, message_id):
    try:
        bot.delete_message(chat_id, message_id)
    except Exception:
        pass


@bot.message_handler(commands=["start", "help"])
def start_command(message):
    bot.send_message(
        message.chat.id,
        "Hello. I am a Leonardo AI image bot.\n\n"
        "Send me a text prompt, and I will generate an image for you.\n"
        "Commands:\n"
        "/start - show the bot description\n"
        "/help - show the bot description",
    )


@bot.message_handler(func=lambda message: bool(message.text and message.text.strip()))
def generate_image_from_message(message):
    prompt = message.text.strip()
    image_path = None
    status_message = None

    try:
        bot.send_chat_action(message.chat.id, "typing")
        status_message = bot.send_message(message.chat.id, "Generating image...")

        api = LeonardoAPI(
            api_key=LEONARDO_API_KEY,
            model_id=LEONARDO_MODEL_ID,
            width=IMAGE_WIDTH,
            height=IMAGE_HEIGHT,
            request_timeout=REQUEST_TIMEOUT_SECONDS,
            poll_interval=POLL_INTERVAL_SECONDS,
            poll_timeout=POLL_TIMEOUT_SECONDS,
        )
        image_path = api.generate_image(
            prompt,
            filename=os.path.join(
                GENERATED_IMAGES_DIR,
                f"generated_image_{message.message_id}.jpg",
            ),
        )
        bot.send_chat_action(message.chat.id, "upload_photo")
        with open(image_path, "rb") as image_file:
            bot.send_photo(message.chat.id, image_file, caption=f"Prompt: {prompt}")
    except ValueError:
        bot.send_message(message.chat.id, "Send a non-empty text prompt.")
    except LeonardoAPIError as error:
        bot.send_message(message.chat.id, f"Could not generate the image: {error}")
    except Exception:
        bot.send_message(
            message.chat.id,
            "An unexpected error occurred while generating the image.",
        )
    finally:
        if status_message is not None:
            delete_message_if_possible(message.chat.id, status_message.message_id)
        remove_file_if_exists(image_path)


if __name__ == "__main__":
    validate_config()
    bot.infinity_polling()
