import unittest
from src.providers import create_provider, FakeProvider, OpenAIProvider, GeminiProvider, ProviderError


class ProviderTests(unittest.TestCase):
    def test_known_provider_selection(self):
        self.assertIsInstance(create_provider("fake"), FakeProvider)
        self.assertIsInstance(create_provider("openai", openai_key="test"), OpenAIProvider)
        self.assertIsInstance(create_provider("gemini", gemini_key="test"), GeminiProvider)

    def test_unknown_provider_rejected(self):
        with self.assertRaises(ValueError):
            create_provider("not-a-provider")

    def test_missing_openai_key_fails_locally(self):
        provider = OpenAIProvider(api_key="")
        with self.assertRaisesRegex(ProviderError, "no network request was made"):
            provider.validate_config()

    def test_missing_gemini_key_fails_locally(self):
        provider = GeminiProvider(api_key="")
        with self.assertRaisesRegex(ProviderError, "no network request was made"):
            provider.validate_config()


if __name__ == "__main__":
    unittest.main()
