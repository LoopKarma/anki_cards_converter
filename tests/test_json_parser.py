"""Tests for JSON parser module."""

import json
import tempfile
from pathlib import Path

import pytest

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from json_parser import (
    JsonParseError,
    parse_card,
    parse_deck,
    parse_field,
    parse_json_file,
    parse_json_string,
)
from models import Card, Deck, Field


class TestParseField:
    """Tests for parse_field function."""

    def test_minimal_field(self):
        """Test parsing field with only required name."""
        data = {"name": "Front"}
        field = parse_field(data)

        assert field.name == "Front"
        assert field.type == "text"
        assert field.sides == "11"
        assert field.lang is None

    def test_full_text_field(self):
        """Test parsing text field with all attributes."""
        data = {
            "name": "Question",
            "type": "text",
            "lang": "en-US",
            "sides": "10",
        }
        field = parse_field(data)

        assert field.name == "Question"
        assert field.type == "text"
        assert field.lang == "en-US"
        assert field.sides == "10"

    def test_code_field(self):
        """Test parsing code field."""
        data = {
            "name": "Code",
            "type": "code",
            "lang": "python",
            "sides": "01",
        }
        field = parse_field(data)

        assert field.name == "Code"
        assert field.type == "code"
        assert field.lang == "python"

    def test_japanese_field(self):
        """Test parsing japanese field with furigana."""
        data = {
            "name": "Word",
            "type": "japanese",
            "furigana": "hint",
            "sides": "11",
        }
        field = parse_field(data)

        assert field.name == "Word"
        assert field.type == "japanese"
        assert field.furigana == "hint"

    def test_chinese_field(self):
        """Test parsing chinese field with pinyin."""
        data = {
            "name": "Character",
            "type": "chinese",
            "pinyin": "always",
            "lang": "zh-CN",
            "sides": "11",
        }
        field = parse_field(data)

        assert field.name == "Character"
        assert field.type == "chinese"
        assert field.pinyin == "always"
        assert field.lang == "zh-CN"

    def test_tts_field(self):
        """Test parsing TTS field with rate."""
        data = {
            "name": "Pronunciation",
            "type": "tts",
            "lang": "en-US",
            "rate": "0.8",
            "sides": "01",
        }
        field = parse_field(data)

        assert field.name == "Pronunciation"
        assert field.type == "tts"
        assert field.rate == "0.8"

    def test_missing_name_raises_error(self):
        """Test that missing name raises JsonParseError."""
        data = {"type": "text"}

        with pytest.raises(JsonParseError, match="must have a 'name'"):
            parse_field(data)


class TestParseCard:
    """Tests for parse_card function."""

    def test_card_with_values(self):
        """Test parsing card with values."""
        data = {
            "values": {
                "Front": "Hello",
                "Back": "World",
            }
        }
        card = parse_card(data)

        assert card.values["Front"] == "Hello"
        assert card.values["Back"] == "World"
        assert card.tags == []

    def test_card_with_tags(self):
        """Test parsing card with tags."""
        data = {
            "tags": ["verbs", "common"],
            "values": {"Front": "to eat"},
        }
        card = parse_card(data)

        assert card.tags == ["verbs", "common"]

    def test_empty_card(self):
        """Test parsing empty card."""
        card = parse_card({})

        assert card.values == {}
        assert card.tags == []


class TestParseDeck:
    """Tests for parse_deck function."""

    def test_minimal_deck(self):
        """Test parsing deck with only name."""
        data = {"name": "My Deck"}
        deck = parse_deck(data)

        assert deck.name == "My Deck"
        assert deck.fields == []
        assert deck.cards == []
        assert deck.tags == []

    def test_full_deck(self):
        """Test parsing complete deck."""
        data = {
            "name": "Spanish Vocabulary",
            "tags": ["language", "spanish"],
            "fields": [
                {"name": "Front", "type": "text", "lang": "en-US", "sides": "10"},
                {"name": "Back", "type": "text", "lang": "es-ES", "sides": "01"},
            ],
            "cards": [
                {
                    "tags": ["verbs"],
                    "values": {"Front": "to eat", "Back": "comer"},
                },
                {
                    "tags": ["nouns"],
                    "values": {"Front": "house", "Back": "casa"},
                },
            ],
        }
        deck = parse_deck(data)

        assert deck.name == "Spanish Vocabulary"
        assert deck.tags == ["language", "spanish"]
        assert len(deck.fields) == 2
        assert len(deck.cards) == 2
        assert deck.fields[0].name == "Front"
        assert deck.fields[1].lang == "es-ES"
        assert deck.cards[0].values["Back"] == "comer"

    def test_missing_name_raises_error(self):
        """Test that missing name raises JsonParseError."""
        data = {"fields": [], "cards": []}

        with pytest.raises(JsonParseError, match="must have a 'name'"):
            parse_deck(data)


class TestParseJsonString:
    """Tests for parse_json_string function."""

    def test_valid_json(self):
        """Test parsing valid JSON string."""
        json_str = '{"name": "Test Deck", "tags": ["test"]}'
        deck = parse_json_string(json_str)

        assert deck.name == "Test Deck"
        assert deck.tags == ["test"]

    def test_invalid_json_raises_error(self):
        """Test that invalid JSON raises JsonParseError."""
        with pytest.raises(JsonParseError, match="Invalid JSON"):
            parse_json_string("not valid json {")


class TestParseJsonFile:
    """Tests for parse_json_file function."""

    def test_parse_file(self):
        """Test parsing JSON from file."""
        data = {
            "name": "File Deck",
            "fields": [{"name": "Question", "type": "text"}],
            "cards": [{"values": {"Question": "What?"}}],
        }

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            json.dump(data, f)
            f.flush()

            deck = parse_json_file(f.name)

            assert deck.name == "File Deck"
            assert len(deck.fields) == 1
            assert len(deck.cards) == 1

        Path(f.name).unlink()

    def test_nonexistent_file_raises_error(self):
        """Test that nonexistent file raises error."""
        with pytest.raises(JsonParseError, match="Cannot read file"):
            parse_json_file("/nonexistent/path/deck.json")


class TestSampleFiles:
    """Tests for parsing sample JSON files."""

    def test_parse_sample_deck(self):
        """Test parsing sample_deck.json."""
        sample_path = Path(__file__).parent.parent / "examples" / "sample_deck.json"
        if sample_path.exists():
            deck = parse_json_file(sample_path)

            assert deck.name == "Spanish Vocabulary"
            assert "language" in deck.tags
            assert len(deck.fields) == 3
            assert len(deck.cards) == 4

    def test_parse_programming_deck(self):
        """Test parsing programming_deck.json."""
        sample_path = Path(__file__).parent.parent / "examples" / "programming_deck.json"
        if sample_path.exists():
            deck = parse_json_file(sample_path)

            assert deck.name == "Programming Concepts"
            assert "programming" in deck.tags
            assert len(deck.fields) == 4
            assert len(deck.cards) == 3

            # Verify different field types
            field_types = {f.name: f.type for f in deck.fields}
            assert field_types["Question"] == "text"
            assert field_types["Answer"] == "rich-text"
            assert field_types["Code"] == "code"
            assert field_types["Complexity"] == "tex"
