"""Entry point: complaint -> classification -> JSON -> SQL database."""

import argparse
import json
import logging
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from classifier import classify
from database import DEFAULT_DB_PATH, list_complaints, save_complaint
from models import MAX_COMPLAINT_LENGTH, ComplaintInput, ComplaintRecord


def process_complaint(
    text: str, use_llm: bool = True, db_path: Path = DEFAULT_DB_PATH
) -> ComplaintRecord:
    """Run the full workflow for one complaint and return the stored record."""
    complaint = ComplaintInput(complaint=text).complaint
    classification, method = classify(complaint, use_llm)
    record = ComplaintRecord(
        complaint=complaint, classified_by=method, **classification.model_dump()
    )
    return save_complaint(record, db_path)


def to_json(records: ComplaintRecord | list[ComplaintRecord]) -> str:
    if isinstance(records, list):
        data = [record.model_dump(mode="json") for record in records]
    else:
        data = records.model_dump(mode="json")
    return json.dumps(data, indent=4, ensure_ascii=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Intelligent Maintenance Agent")
    parser.add_argument("complaint", nargs="?", help="complaint text (prompts if omitted)")
    parser.add_argument("--file", type=Path, help="process a text file, one complaint per line")
    parser.add_argument("--output", type=Path, help="with --file: also save the JSON here")
    parser.add_argument("--list", action="store_true", help="show all stored complaints")
    parser.add_argument("--rules", action="store_true", help="use keyword rules, not the LLM")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="database path")
    return parser.parse_args()


def process_file(args: argparse.Namespace) -> None:
    records = []
    for line in args.file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            records.append(process_complaint(line, not args.rules, args.db))
        except ValidationError:
            print(f"Skipped invalid complaint: {line[:60]!r}", file=sys.stderr)
    output = to_json(records)
    print(output)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")


def main() -> int:
    load_dotenv(Path(__file__).parent / ".env")
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    # Windows consoles may default to an encoding that cannot print every character.
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()

    try:
        if args.list:
            print(to_json(list_complaints(args.db)))
        elif args.file:
            process_file(args)
        else:
            text = args.complaint
            if text is None:
                text = input("Enter maintenance complaint: ")
            record = process_complaint(text, not args.rules, args.db)
            print(to_json(record))
            print(f"Stored in database with id {record.id}.", file=sys.stderr)
    except ValidationError:
        print(f"Error: a complaint must be 3-{MAX_COMPLAINT_LENGTH} characters.", file=sys.stderr)
        return 1
    except (OSError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
