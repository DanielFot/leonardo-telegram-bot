import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from leonardo_api import LeonardoAPI, LeonardoAPIError


class LeonardoAPITestCase(unittest.TestCase):
    @patch("leonardo_api.time.sleep", return_value=None)
    @patch("leonardo_api.requests.get")
    @patch("leonardo_api.requests.post")
    def test_generate_image_saves_file(self, mock_post, mock_get, _mock_sleep):
        mock_post_response = MagicMock()
        mock_post_response.json.return_value = {
            "sdGenerationJob": {"generationId": "job-123"}
        }
        mock_post_response.raise_for_status.return_value = None
        mock_post.return_value = mock_post_response

        mock_status_response = MagicMock()
        mock_status_response.json.return_value = {
            "generations_by_pk": {
                "generated_images": [{"url": "https://example.com/image.jpg"}]
            }
        }
        mock_status_response.raise_for_status.return_value = None

        mock_download_response = MagicMock()
        mock_download_response.content = b"fake-image-bytes"
        mock_download_response.raise_for_status.return_value = None

        mock_get.side_effect = [mock_status_response, mock_download_response]

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "generated_image.jpg")
            api = LeonardoAPI(api_key="key", model_id="model")
            image_path = api.generate_image("A cat in space", filename=filename)

            self.assertEqual(image_path, filename)
            self.assertTrue(os.path.exists(image_path))
            with open(image_path, "rb") as image_file:
                self.assertEqual(image_file.read(), b"fake-image-bytes")

    @patch("leonardo_api.time.sleep", return_value=None)
    @patch("leonardo_api.requests.get")
    @patch("leonardo_api.requests.post")
    def test_generate_image_raises_timeout_error(self, mock_post, mock_get, _mock_sleep):
        mock_post_response = MagicMock()
        mock_post_response.json.return_value = {
            "sdGenerationJob": {"generationId": "job-123"}
        }
        mock_post_response.raise_for_status.return_value = None
        mock_post.return_value = mock_post_response

        mock_status_response = MagicMock()
        mock_status_response.json.return_value = {
            "generations_by_pk": {"generated_images": []}
        }
        mock_status_response.raise_for_status.return_value = None
        mock_get.return_value = mock_status_response

        api = LeonardoAPI(
            api_key="key",
            model_id="model",
            poll_interval=0,
            poll_timeout=0,
        )

        with self.assertRaises(LeonardoAPIError):
            api.generate_image("A castle on the moon")


if __name__ == "__main__":
    unittest.main()
