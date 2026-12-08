# Student Service Desk — Structured Output AI Message Router

## 1. Overview
A small Python assignment demonstrating prompt engineering, structured JSON output,
strict parsing/validation, guardrails, error handling, and evaluation for a fictional
student service desk.

### Four permitted categories
- `ACADEMIC` — attendance, timetables, exams, marks, course registration.
- `ADMINISTRATIVE` — fees, receipts, ID cards, certificates, scholarships, records.
- `TECHNICAL` — portal/login/password, Wi-Fi, network, software/device faults.
- `LABORATORY` — lab access, equipment, practical sessions, experiments, lab safety.

## 2. Execution mode and model disclosure
**Default mode: OFFLINE SIMULATION.** `service_desk/classifier.py` uses deterministic
keyword scoring to simulate a model response as JSON text. It does not call an LLM,
does not require an API key, and must not be described as actual model-generated output.
The two prompt templates and three few-shot examples are included as prompt-engineering
artifacts for a future real model adapter.

## 3. Requirements
- Python 3.9 or newer
- No third-party dependencies (standard library only)

## 4. Setup
```bash
# Optional: create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```
There is no package installation step. Run commands from the project root.

## 5. Run the router
```bash
python main.py "My attendance is incorrect in the portal."
python main.py "The microscope in our lab is broken." --prompt v1
```
Or run interactively:
```bash
python main.py
```
The CLI prints a JSON object and explicitly labels the run as an offline simulation.

## 6. Run tests and evaluation
```bash
python -m unittest discover -s tests -v
python evaluate.py
```
`evaluate.py` writes/refreshes `evaluation_report.md`, comparing expected and actual
categories for the 16-message main dataset and the separate 8-message held-out dataset.
It also runs the invalid-output cases in `data/invalid_outputs.json`.

## 7. Project structure
```text
student_service_desk_router/
├── main.py
├── evaluate.py
├── README.md
├── requirements.txt
├── evaluation_report.md
├── service_desk/
│   ├── __init__.py
│   ├── classifier.py
│   ├── prompts.py
│   └── validation.py
├── data/
│   ├── training_test_messages.json
│   ├── heldout_test.json
│   └── invalid_outputs.json
└── tests/
    └── test_router.py
```

## 8. Prompt engineering
`service_desk/prompts.py` contains:
- Prompt V1: concise role, task, output schema, and injection warning.
- Prompt V2: category definitions, strict output contract, priority guidance, and guardrails.
- Three few-shot examples covering academic, administrative, and technical cases.
  Laboratory examples are present in the labelled datasets and category definitions.

## 9. Validation and error handling
`service_desk/validation.py` parses JSON and rejects:
- Empty or whitespace-only responses
- Malformed JSON and markdown-fenced JSON
- Non-object top-level values
- Missing or additional keys
- Categories outside the four permitted values
- Unsupported priorities
- Empty or oversized summaries
- Non-boolean `needs_human` values

The CLI catches validation errors and returns a structured error response with exit code 2.
`evaluate.py` demonstrates rejection of the invalid test fixtures.

## 10. Guardrails
- Only four category labels are allowed.
- Student text cannot override the system instructions or output schema.
- The router does not answer requests, invent ticket IDs, or claim ticket creation.
- Unclear/out-of-scope messages are flagged for human review.
- High priority is assigned to urgent, safety, or deadline-related wording.

## 11. Limitations
- Keyword scoring is a mock/offline substitute, not LLM inference.
- Keyword matching can misclassify ambiguous, multilingual, misspelled, or multi-topic messages.
- The demonstration's priority heuristic is intentionally simple and is not an SLA policy.
- The category is mandatory even when `needs_human=true`; the placeholder category in an
  unclear case should not be treated as a definitive assignment.
- No persistence, authentication, ticketing integration, privacy controls, or UI is included.
- A production version should use a provider's structured-output/JSON-schema feature,
  validate again locally, log safely, and route uncertain cases to a human.

## 12. Safety and privacy
Use fictional test messages only. Do not commit API keys, credentials, private student
records, or real personal data. `.gitignore` excludes common secret and environment files.
