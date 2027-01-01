import unittest
from unittest.mock import patch

from jarvis.ai_provider import ask_model


class ProviderDispatcherTests(unittest.TestCase):
    @patch("jarvis.ai_provider.ask_deepseek")
    def test_deepseek_dispatch(self, mocked):
        mocked.return_value = {"content": "ok", "error": None}
        result = ask_model("hello", provider="deepseek", api_keys={"deepseek": "secret"})
        self.assertEqual(result["content"], "ok")
        mocked.assert_called_once()

    @patch("jarvis.ai_provider.ask_gigachat")
    def test_gigachat_dispatch(self, mocked):
        mocked.return_value = {"content": "ok", "error": None}
        result = ask_model("hello", provider="gigachat", api_keys={"gigachat": "auth-key"})
        self.assertEqual(result["content"], "ok")
        mocked.assert_called_once()

    @patch("jarvis.ai_provider.ask_openai")
    def test_openai_dispatch(self, mocked):
        mocked.return_value = {"content": "ok", "error": None}
        result = ask_model("hello", provider="openai", api_keys={"openai": "secret"})
        self.assertEqual(result["content"], "ok")
        mocked.assert_called_once()

    def test_missing_key_is_reported_by_adapter(self):
        with patch("jarvis.ai_provider.ask_openai") as mocked:
            mocked.return_value = {"content": "", "error": "missing"}
            result = ask_model("hello", provider="openai")
        self.assertEqual(result["error"], "missing")

    def test_unknown_provider_is_safe(self):
        result = ask_model("hello", provider="unknown")
        self.assertEqual(result["content"], "")
        self.assertIn("Неизвестный", result["error"])


if __name__ == "__main__":
    unittest.main()
