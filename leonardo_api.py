import os
import time

import requests


GENERATIONS_URL = "https://cloud.leonardo.ai/api/rest/v1/generations"


class LeonardoAPIError(Exception):
    pass


class LeonardoAPI:
    def __init__(
        self,
        api_key,
        model_id,
        width=512,
        height=512,
        request_timeout=30,
        poll_interval=2,
        poll_timeout=60,
    ):
        self.api_key = api_key
        self.model_id = model_id
        self.width = width
        self.height = height
        self.request_timeout = request_timeout
        self.poll_interval = poll_interval
        self.poll_timeout = poll_timeout
        self.headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "authorization": f"Bearer {api_key}",
        }

    def generate_image(self, prompt, filename="generated_image.jpg"):
        clean_prompt = prompt.strip()
        if not clean_prompt:
            raise ValueError("Prompt must not be empty.")

        generation_id = self._start_generation(clean_prompt)
        image_url = self._wait_for_image_url(generation_id)
        image_bytes = self._download_image(image_url)
        return self._save_image(image_bytes, filename)

    def _start_generation(self, prompt):
        payload = {
            "height": self.height,
            "width": self.width,
            "modelId": self.model_id,
            "prompt": prompt,
        }

        response = requests.post(
            GENERATIONS_URL,
            json=payload,
            headers=self.headers,
            timeout=self.request_timeout,
        )
        response.raise_for_status()

        try:
            return response.json()["sdGenerationJob"]["generationId"]
        except (KeyError, TypeError) as error:
            raise LeonardoAPIError("Leonardo API did not return a generation ID.") from error

    def _wait_for_image_url(self, generation_id):
        result_url = f"{GENERATIONS_URL}/{generation_id}"
        deadline = time.time() + self.poll_timeout

        while time.time() < deadline:
            response = requests.get(
                result_url,
                headers=self.headers,
                timeout=self.request_timeout,
            )
            response.raise_for_status()

            data = response.json()
            image_url = self._extract_image_url(data)
            if image_url:
                return image_url

            time.sleep(self.poll_interval)

        raise LeonardoAPIError("Image generation timed out.")

    @staticmethod
    def _extract_image_url(data):
        generated_images = (
            data.get("generations_by_pk", {}).get("generated_images", [])
        )
        if not generated_images:
            return None
        return generated_images[0].get("url")

    def _download_image(self, image_url):
        response = requests.get(image_url, timeout=self.request_timeout)
        response.raise_for_status()
        return response.content

    @staticmethod
    def _save_image(image_bytes, filename):
        directory = os.path.dirname(filename)
        if directory:
            os.makedirs(directory, exist_ok=True)

        with open(filename, "wb") as file:
            file.write(image_bytes)

        return filename
