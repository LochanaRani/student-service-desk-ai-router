"""CLI entry point for the Student Service Desk Router."""
import argparse
import json
from service_desk.classifier import route_message
from service_desk.validation import OutputValidationError


def main():
    parser = argparse.ArgumentParser(description="Offline student service desk message router")
    parser.add_argument("message", nargs="?", help="Student message to classify")
    parser.add_argument("--prompt", choices=("v1", "v2"), default="v2")
    args = parser.parse_args()
    message = args.message if args.message is not None else input("Enter student message: ")
    try:
        result = route_message(message, args.prompt)
        print(json.dumps(result, indent=2))
        print("\nExecution mode: OFFLINE SIMULATION (not an actual LLM response).")
    except OutputValidationError as exc:
        print(json.dumps({"error": str(exc), "needs_human": True}, indent=2))
        raise SystemExit(2)


if __name__ == "__main__":
    main()
