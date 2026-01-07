"""JSON parser for converting JSON deck definitions to models."""

import json
from pathlib import Path
from typing import Union

from models import Card, Deck, Field


class JsonParseError(Exception):
    """Raised when JSON parsing fails."""
    pass


def parse_field(field_data: dict) -> Field:
    """Parse a single field definition from JSON.

    Args:
        field_data: Dictionary containing field definition

    Returns:
        Field object

    Raises:
        JsonParseError: If required fields are missing
    """
    if "name" not in field_data:
        raise JsonParseError("Field must have a 'name'")

    return Field(
        name=field_data["name"],
        type=field_data.get("type", "text"),
        lang=field_data.get("lang"),
        sides=field_data.get("sides", "11"),
        furigana=field_data.get("furigana"),
        pinyin=field_data.get("pinyin"),
        rate=field_data.get("rate"),
    )


def parse_card(card_data: dict) -> Card:
    """Parse a single card from JSON.

    Args:
        card_data: Dictionary containing card data

    Returns:
        Card object
    """
    return Card(
        values=card_data.get("values", {}),
        tags=card_data.get("tags", []),
    )


def parse_deck(data: dict) -> Deck:
    """Parse a complete deck from JSON dictionary.

    Args:
        data: Dictionary containing deck definition

    Returns:
        Deck object

    Raises:
        JsonParseError: If required fields are missing
    """
    if "name" not in data:
        raise JsonParseError("Deck must have a 'name'")

    fields = [parse_field(f) for f in data.get("fields", [])]
    cards = [parse_card(c) for c in data.get("cards", [])]

    return Deck(
        name=data["name"],
        fields=fields,
        cards=cards,
        tags=data.get("tags", []),
    )


def parse_json_string(json_string: str) -> Deck:
    """Parse a deck from a JSON string.

    Args:
        json_string: JSON string containing deck definition

    Returns:
        Deck object

    Raises:
        JsonParseError: If JSON is invalid or required fields are missing
    """
    try:
        data = json.loads(json_string)
    except json.JSONDecodeError as e:
        raise JsonParseError(f"Invalid JSON: {e}")

    return parse_deck(data)


def parse_json_file(file_path: Union[str, Path]) -> Deck:
    """Parse a deck from a JSON file.

    Args:
        file_path: Path to JSON file

    Returns:
        Deck object

    Raises:
        JsonParseError: If file cannot be read or JSON is invalid
        FileNotFoundError: If file does not exist
    """
    path = Path(file_path)
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as e:
        raise JsonParseError(f"Cannot read file: {e}")

    return parse_json_string(content)
