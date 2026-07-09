import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TELEGRAM_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN",
    "123456:PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE",
)
LEONARDO_API_KEY = os.getenv(
    "LEONARDO_API_KEY",
    "PASTE_YOUR_LEONARDO_API_KEY_HERE",
)
LEONARDO_MODEL_ID = os.getenv(
    "LEONARDO_MODEL_ID",
    "6bef9f1b-29cb-40c7-b9df-32b51c1f67d3",
)

IMAGE_WIDTH = int(os.getenv("LEONARDO_IMAGE_WIDTH", "512"))
IMAGE_HEIGHT = int(os.getenv("LEONARDO_IMAGE_HEIGHT", "512"))
REQUEST_TIMEOUT_SECONDS = int(os.getenv("LEONARDO_REQUEST_TIMEOUT", "30"))
POLL_INTERVAL_SECONDS = float(os.getenv("LEONARDO_POLL_INTERVAL", "2"))
POLL_TIMEOUT_SECONDS = int(os.getenv("LEONARDO_POLL_TIMEOUT", "60"))
GENERATED_IMAGES_DIR = os.path.join(BASE_DIR, "generated_images")
