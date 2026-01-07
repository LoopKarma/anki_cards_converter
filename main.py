"""CLI for converting flashcard JSON files to AlgoApp XML format."""

import argparse
import sys
from pathlib import Path

from exporter import convert_json_to_xml, export_to_xml, export_to_zip
from json_parser import JsonParseError, parse_json_file


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="anki-cards",
        description="Convert flashcard JSON files to AlgoApp XML format",
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Input JSON file",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Output file path (default: input filename with .xml extension)",
    )
    parser.add_argument(
        "-z", "--zip",
        action="store_true",
        help="Output as ZIP archive instead of XML",
    )
    parser.add_argument(
        "--no-pretty",
        action="store_true",
        help="Disable pretty-printing (compact XML output)",
    )

    args = parser.parse_args()

    # Validate input file
    if not args.input.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        return 1

    if not args.input.suffix.lower() == ".json":
        print(f"Warning: Input file does not have .json extension", file=sys.stderr)

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        extension = ".zip" if args.zip else ".xml"
        output_path = args.input.with_suffix(extension)

    # Convert
    try:
        deck = parse_json_file(args.input)
        pretty = not args.no_pretty

        if args.zip:
            result = export_to_zip(deck, output_path, pretty=pretty)
        else:
            result = export_to_xml(deck, output_path, pretty=pretty)

        print(f"Created: {result}")
        print(f"  Deck: {deck.name}")
        print(f"  Fields: {len(deck.fields)}")
        print(f"  Cards: {len(deck.cards)}")
        return 0

    except JsonParseError as e:
        print(f"Error parsing JSON: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
