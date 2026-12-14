# Week 2 – Multi-Provider LLM Chat

A Python command-line chat demo with explicit provider selection, normalized results, local credential validation, isolated conversations, and an asynchronous streaming simulation.

## Requirements
- Python 3.10+
- Optional genuine provider calls: install `requirements.txt`, copy `.env.example` to `.env`, and add your own `OPENAI_API_KEY` or `GEMINI_API_KEY`. `python-dotenv` loads the local file.
- Never commit `.env`. `.env.example` is a safe template.

## Run on Windows
```cmd
cd week-02
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py -m src.main
```
Choose `fake`, `openai`, or `gemini`. The `fake` provider works offline. Type `exit` to quit.

## Run tests
From this folder:
```cmd
py -m unittest discover -s tests -v
```
Record the actual test output in `evaluation.csv`; do not mark tests as passing before running them.

## Architecture and key handling
The CLI is the user-facing client. The application layer validates input, selects an adapter, maintains conversation state, and logs request metadata. Provider adapters communicate with OpenAI or Gemini. API keys are read by the application process from environment variables and are never embedded in client-side code or committed to source control. Missing credentials are rejected before a network call.

## Error handling and logging
Empty provider text is not displayed as a successful answer. Timeouts and provider exceptions receive safe UI messages. The request log records timestamp, request ID, and provider mode only; it does not record prompt or response text. Retries are not automatic, avoiding unbounded retry loops and duplicate side effects.

## Conversations and streaming
Each conversation has its own message list, avoiding a shared global history. `streaming.py` uses an async generator to simulate three text chunks, assembles them, and reports interrupted streams as incomplete. Chunks are treated as arbitrary text fragments, not complete words or JSON objects.

## Boundary and regression testing
Tests cover unknown providers, missing credentials, empty and valid responses, timeout exceptions, empty streams, interrupted streams, and independent conversation objects. Re-run the full test suite after every fix.

## Key observations
1. Streaming can improve perceived responsiveness by showing partial output earlier, even when total generation time is similar.
2. An HTTP-successful response can still be empty or unusable, so application-level validation is necessary.
3. Offline fake-provider tests validate adapter and orchestration behavior without API charges. Genuine provider calls are not verified by the offline test suite; test them separately only when valid credentials and network access are available.

## Provider integration note
OpenAI uses the Chat Completions interface. Gemini uses the current `google-genai` SDK (`from google import genai`), not the legacy `google-generativeai` package. Model availability and supported parameters can vary by account and model.
