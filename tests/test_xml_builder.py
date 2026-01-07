"""Tests for XML builder module."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import Card, Deck, Field
from xml_builder import build_deck_xml, deck_to_xml_string


class TestBuildDeckXml:
    """Tests for build_deck_xml function."""

    def test_minimal_deck(self):
        """Test building XML for minimal deck."""
        deck = Deck(name="Test Deck")
        root = build_deck_xml(deck)

        assert root.tag == "deck"
        assert root.get("name") == "Test Deck"
        assert root.find("fields") is not None
        assert root.find("cards") is not None

    def test_deck_with_tags(self):
        """Test deck tags are comma-separated."""
        deck = Deck(name="Test", tags=["tag1", "tag2", "tag3"])
        root = build_deck_xml(deck)

        assert root.get("tags") == "tag1,tag2,tag3"

    def test_text_field(self):
        """Test text field XML structure."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Front", type="text", lang="en-US", sides="10")],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/text")

        assert field_elem is not None
        assert field_elem.get("name") == "Front"
        assert field_elem.get("lang") == "en-US"
        assert field_elem.get("sides") == "10"

    def test_code_field(self):
        """Test code field XML structure."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Code", type="code", lang="python", sides="01")],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/code")

        assert field_elem is not None
        assert field_elem.get("name") == "Code"
        assert field_elem.get("lang") == "python"

    def test_japanese_field(self):
        """Test japanese field with furigana."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Word", type="japanese", furigana="hint", sides="11")],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/japanese")

        assert field_elem is not None
        assert field_elem.get("furigana") == "hint"

    def test_chinese_field(self):
        """Test chinese field with pinyin."""
        deck = Deck(
            name="Test",
            fields=[
                Field(
                    name="Char", type="chinese", pinyin="always", lang="zh-CN", sides="11"
                )
            ],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/chinese")

        assert field_elem is not None
        assert field_elem.get("pinyin") == "always"
        assert field_elem.get("lang") == "zh-CN"

    def test_tts_field(self):
        """Test TTS field with rate."""
        deck = Deck(
            name="Test",
            fields=[
                Field(name="Speech", type="tts", lang="en-US", rate="0.8", sides="01")
            ],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/tts")

        assert field_elem is not None
        assert field_elem.get("rate") == "0.8"

    def test_tex_field(self):
        """Test TeX field."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Formula", type="tex", sides="11")],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/tex")

        assert field_elem is not None
        assert field_elem.get("name") == "Formula"

    def test_markdown_field(self):
        """Test markdown field."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Notes", type="markdown", sides="01")],
        )
        root = build_deck_xml(deck)
        field_elem = root.find("fields/markdown")

        assert field_elem is not None
        assert field_elem.get("name") == "Notes"

    def test_card_with_values(self):
        """Test card XML structure."""
        deck = Deck(
            name="Test",
            fields=[
                Field(name="Front", type="text"),
                Field(name="Back", type="text"),
            ],
            cards=[
                Card(values={"Front": "Hello", "Back": "World"}),
            ],
        )
        root = build_deck_xml(deck)
        card_elem = root.find("cards/card")

        assert card_elem is not None
        front = card_elem.find("text[@name='Front']")
        back = card_elem.find("text[@name='Back']")
        assert front is not None
        assert front.text == "Hello"
        assert back is not None
        assert back.text == "World"

    def test_card_with_tags(self):
        """Test card tags are comma-separated."""
        deck = Deck(
            name="Test",
            fields=[Field(name="Q", type="text")],
            cards=[Card(values={"Q": "test"}, tags=["tag1", "tag2"])],
        )
        root = build_deck_xml(deck)
        card_elem = root.find("cards/card")

        assert card_elem.get("tags") == "tag1,tag2"

    def test_card_with_different_field_types(self):
        """Test card with mixed field types."""
        deck = Deck(
            name="Test",
            fields=[
                Field(name="Question", type="text"),
                Field(name="Code", type="code", lang="python"),
                Field(name="Formula", type="tex"),
            ],
            cards=[
                Card(
                    values={
                        "Question": "What is this?",
                        "Code": "print('hello')",
                        "Formula": "x^2",
                    }
                ),
            ],
        )
        root = build_deck_xml(deck)
        card_elem = root.find("cards/card")

        question = card_elem.find("text[@name='Question']")
        code = card_elem.find("code[@name='Code']")
        formula = card_elem.find("tex[@name='Formula']")

        assert question.text == "What is this?"
        assert code.text == "print('hello')"
        assert formula.text == "x^2"


class TestDeckToXmlString:
    """Tests for deck_to_xml_string function."""

    def test_xml_string_output(self):
        """Test XML string generation."""
        deck = Deck(
            name="Test Deck",
            fields=[Field(name="Front", type="text")],
            cards=[Card(values={"Front": "Hello"})],
        )
        xml_str = deck_to_xml_string(deck, pretty=False)

        assert '<deck name="Test Deck">' in xml_str
        assert "<fields>" in xml_str
        assert "<cards>" in xml_str

    def test_pretty_output(self):
        """Test pretty-printed XML has indentation."""
        deck = Deck(name="Test")
        xml_str = deck_to_xml_string(deck, pretty=True)

        # Pretty output should have newlines and indentation
        assert "\n" in xml_str
        assert "  " in xml_str  # indentation

    def test_xml_declaration(self):
        """Test pretty output includes XML declaration."""
        deck = Deck(name="Test")
        xml_str = deck_to_xml_string(deck, pretty=True)

        assert xml_str.startswith("<?xml")


class TestRoundTrip:
    """Tests for JSON to XML round-trip conversion."""

    def test_spanish_vocabulary_conversion(self):
        """Test converting Spanish vocabulary deck."""
        deck = Deck(
            name="Spanish Vocabulary",
            tags=["language", "spanish"],
            fields=[
                Field(name="Front", type="text", lang="en-US", sides="10"),
                Field(name="Back", type="text", lang="es-ES", sides="01"),
                Field(name="Example", type="markdown", sides="01"),
            ],
            cards=[
                Card(
                    tags=["verbs"],
                    values={
                        "Front": "to eat",
                        "Back": "comer",
                        "Example": "**Yo como** una manzana.",
                    },
                ),
            ],
        )

        xml_str = deck_to_xml_string(deck, pretty=False)

        # Verify structure
        root = ET.fromstring(xml_str)
        assert root.get("name") == "Spanish Vocabulary"
        assert root.get("tags") == "language,spanish"

        # Verify fields
        fields = root.find("fields")
        assert len(list(fields)) == 3

        # Verify cards
        cards = root.find("cards")
        card = cards.find("card")
        assert card.get("tags") == "verbs"

    def test_programming_deck_conversion(self):
        """Test converting programming concepts deck."""
        deck = Deck(
            name="Programming Concepts",
            tags=["programming", "python"],
            fields=[
                Field(name="Question", type="text", lang="en-US", sides="10"),
                Field(name="Answer", type="rich-text", lang="en-US", sides="01"),
                Field(name="Code", type="code", lang="python", sides="01"),
                Field(name="Complexity", type="tex", sides="01"),
            ],
            cards=[
                Card(
                    tags=["basics"],
                    values={
                        "Question": "What is a list comprehension?",
                        "Answer": "A <b>concise</b> way to create lists",
                        "Code": "squares = [x**2 for x in range(10)]",
                        "Complexity": "O(n)",
                    },
                ),
            ],
        )

        xml_str = deck_to_xml_string(deck, pretty=False)
        root = ET.fromstring(xml_str)

        # Verify different field types in output
        fields = root.find("fields")
        field_tags = [f.tag for f in fields]
        assert "text" in field_tags
        assert "rich-text" in field_tags
        assert "code" in field_tags
        assert "tex" in field_tags

        # Verify card values
        card = root.find("cards/card")
        code_elem = card.find("code[@name='Code']")
        assert code_elem.text == "squares = [x**2 for x in range(10)]"
