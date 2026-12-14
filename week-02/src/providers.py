"""Provider adapters and normalized responses for the Week 2 assignment."""
from dataclasses import dataclass
import os


@dataclass
class ChatResult:
    text: str
    provider: str
    ok: bool = True
    error: str | None = None


class ProviderError(Exception):
    pass


class FakeProvider:
    """Deterministic provider used for offline testing and demos."""
    def __init__(self, result="Hello! This is a simulated response.", error=None):
        self.result = result
        self.error = error

    def send(self, message: str) -> ChatResult:
        if self.error:
            raise self.error
        return ChatResult(text=self.result or "", provider="fake")


class OpenAIProvider:
    def __init__(self, api_key: str | None = None, model: str = "gpt-4o-mini"):
        self.api_key = api_key if api_key is not None else os.getenv("OPENAI_API_KEY")
        self.model = model

    def validate_config(self):
        if not self.api_key:
            raise ProviderError("OPENAI_API_KEY is missing. Add it to your local environment; no network request was made.")

    def send(self, message: str) -> ChatResult:
        self.validate_config()
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": message}],
            )
            text = response.choices[0].message.content or ""
            return ChatResult(text=text, provider="openai")
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"OpenAI request failed: {type(exc).__name__}") from exc


class GeminiProvider:
    def __init__(self, api_key: str | None = None, model: str = "gemini-2.0-flash"):
        self.api_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY")
        self.model = model

    def validate_config(self):
        if not self.api_key:
            raise ProviderError("GEMINI_API_KEY is missing. Add it to your local environment; no network request was made.")

    def send(self, message: str) -> ChatResult:
        self.validate_config()
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(model=self.model, contents=message)
            text = response.text or ""
            return ChatResult(text=text, provider="gemini")
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"Gemini request failed: {type(exc).__name__}") from exc


def create_provider(name: str, *, openai_key=None, gemini_key=None):
    """Select a provider explicitly. Unknown names are never silently replaced."""
    normalized = name.strip().lower()
    if normalized == "fake":
        return FakeProvider()
    if normalized == "openai":
        return OpenAIProvider(api_key=openai_key)
    if normalized == "gemini":
        return GeminiProvider(api_key=gemini_key)
    raise ValueError(f"Unknown provider '{name}'. Choose: fake, openai, gemini.")
