"""XML builder for generating AlgoApp-compatible deck XML."""

import xml.etree.ElementTree as ET
from xml.dom import minidom

from models import Card, Deck, Field


def _build_field_element(field: Field) -> ET.Element:
    """Build an XML element for a field definition.

    Args:
        field: Field object

    Returns:
        XML Element for the field
    """
    # Map field types to XML element names
    type_map = {
        "text": "text",
        "rich-text": "rich-text",
        "markdown": "markdown",
        "code": "code",
        "tts": "tts",
        "tex": "tex",
        "japanese": "japanese",
        "chinese": "chinese",
        "audio": "audio",
        "image": "image",
        "video": "video",
    }

    element_name = type_map.get(field.type, "text")
    element = ET.Element(element_name)

    # Always add name attribute
    element.set("name", field.name)

    # Add sides attribute
    element.set("sides", field.sides)

    # Add lang attribute for types that support it
    if field.lang and field.type in ("text", "rich-text", "tts", "code", "chinese"):
        element.set("lang", field.lang)

    # Add type-specific attributes
    if field.type == "japanese" and field.furigana:
        element.set("furigana", field.furigana)

    if field.type == "chinese" and field.pinyin:
        element.set("pinyin", field.pinyin)

    if field.type == "tts" and field.rate:
        element.set("rate", field.rate)

    return element


def _build_card_element(card: Card, fields: list[Field]) -> ET.Element:
    """Build an XML element for a card.

    Args:
        card: Card object
        fields: List of field definitions (for type information)

    Returns:
        XML Element for the card
    """
    card_element = ET.Element("card")

    # Add tags if present
    if card.tags:
        card_element.set("tags", ",".join(card.tags))

    # Build field-to-type mapping
    field_types = {f.name: f for f in fields}

    # Add card values
    for field_name, value in card.values.items():
        field_def = field_types.get(field_name)
        if field_def:
            element_name = field_def.type if field_def.type != "rich-text" else "rich-text"
            # Normalize element names
            type_map = {
                "text": "text",
                "rich-text": "rich-text",
                "markdown": "markdown",
                "code": "code",
                "tts": "tts",
                "tex": "tex",
                "japanese": "japanese",
                "chinese": "chinese",
            }
            element_name = type_map.get(field_def.type, "text")
        else:
            element_name = "text"

        value_element = ET.SubElement(card_element, element_name)
        value_element.set("name", field_name)
        value_element.text = value

    return card_element


def build_deck_xml(deck: Deck) -> ET.Element:
    """Build the complete XML tree for a deck.

    Args:
        deck: Deck object

    Returns:
        Root XML Element for the deck
    """
    # Create root deck element
    root = ET.Element("deck")
    root.set("name", deck.name)

    if deck.tags:
        root.set("tags", ",".join(deck.tags))

    # Build fields section
    fields_element = ET.SubElement(root, "fields")
    for field in deck.fields:
        field_element = _build_field_element(field)
        fields_element.append(field_element)

    # Build cards section
    cards_element = ET.SubElement(root, "cards")
    for card in deck.cards:
        card_element = _build_card_element(card, deck.fields)
        cards_element.append(card_element)

    return root


def deck_to_xml_string(deck: Deck, pretty: bool = True) -> str:
    """Convert a deck to an XML string.

    Args:
        deck: Deck object
        pretty: Whether to format the output with indentation

    Returns:
        XML string representation of the deck
    """
    root = build_deck_xml(deck)

    if pretty:
        # Use minidom for pretty printing
        rough_string = ET.tostring(root, encoding="unicode")
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ", encoding=None)
    else:
        return ET.tostring(root, encoding="unicode")
