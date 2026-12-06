"""Command-line interface."""

import argparse
import json
import sys

from .catalogue import validate_catalogue_file
from .validation import validate_file


def print_report(errors, success_message, failure_message, as_json):
    report = {
        "valid": not errors,
        "error_count": len(errors),
        "errors": errors,
    }

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif errors:
        print(failure_message)
        for error in errors:
            print("- " + error)
    else:
        print(success_message)

    return 1 if errors else 0


def main():
    parser = argparse.ArgumentParser(
        prog="ndd",
        description="Validate Nepal disaster event datasets and source catalogues."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    event_parser = subparsers.add_parser(
        "validate", help="validate a JSON or JSONL event dataset"
    )
    event_parser.add_argument("file", help="path to event dataset")
    event_parser.add_argument("--json", action="store_true")

    catalogue_parser = subparsers.add_parser(
        "catalogue", help="validate a source catalogue"
    )
    catalogue_parser.add_argument("file", help="path to source catalogue")
    catalogue_parser.add_argument("--json", action="store_true")

    args = parser.parse_args()

    if args.command == "validate":
        errors = validate_file(args.file)
        return print_report(
            errors,
            "Dataset is valid.",
            "Dataset validation failed:",
            args.json,
        )

    if args.command == "catalogue":
        errors = validate_catalogue_file(args.file)
        return print_report(
            errors,
            "Source catalogue is valid.",
            "Catalogue validation failed:",
            args.json,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
