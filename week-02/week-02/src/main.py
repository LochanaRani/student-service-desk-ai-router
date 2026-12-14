"""Interactive command-line chat. Run: python -m src.main"""
from datetime import datetime, timezone
import logging
import uuid

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from src.providers import create_provider, ProviderError
from src.conversations import ConversationStore

logging.basicConfig(filename="outputs/requests.log", level=logging.INFO, format="%(asctime)s %(message)s")


def log_request(provider_name: str, request_id: str):
    # Deliberately excludes prompt and response text.
    logging.info("request_id=%s mode=%s", request_id, provider_name)


def run_chat():
    print("Week 2 Multi-Provider Chat (type 'exit' to quit)")
    provider_name = input("Choose provider [fake/openai/gemini]: ").strip().lower()
    try:
        provider = create_provider(provider_name)
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        return

    # Check credentials before accepting a request or making a network call.
    if hasattr(provider, "validate_config"):
        try:
            provider.validate_config()
        except ProviderError as exc:
            print(f"Configuration error: {exc}")
            return

    store = ConversationStore()
    conversation = store.get(str(uuid.uuid4()))
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not message:
            print("Please enter a non-empty message.")
            continue
        request_id = str(uuid.uuid4())
        log_request(provider_name, request_id)
        conversation.add("user", message)
        try:
            result = provider.send(message)
            if not result.text.strip():
                print("Assistant: The provider returned an empty response. Please try again.")
                continue
            print(f"Assistant: {result.text}")
            conversation.add("assistant", result.text)
        except TimeoutError:
            print("Assistant: The request timed out. Please try again.")
        except Exception as exc:
            print(f"Assistant: Request failed ({type(exc).__name__}). Please try again.")


if __name__ == "__main__":
    run_chat()
