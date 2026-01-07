"""Data models for flashcard deck representation."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Field:
    """Represents a field definition in a deck.

    Attributes:
        name: Field name (required)
        type: Field type - text, rich-text, markdown, code, tts, tex,
              japanese, chinese, audio, image, video
        lang: Language code (e.g., 'en-US', 'es-ES', 'python' for code)
        sides: Two-character string indicating visibility on front/back ('10', '01', '11')
        furigana: For japanese type - 'hint', 'always', 'back', 'off'
        pinyin: For chinese type - 'hint', 'always', 'back', 'off'
        rate: For tts type - speech rate (e.g., '0.8')
    """
    name: str
    type: str = "text"
    lang: Optional[str] = None
    sides: str = "11"
    furigana: Optional[str] = None
    pinyin: Optional[str] = None
    rate: Optional[str] = None


@dataclass
class Card:
    """Represents a single flashcard.

    Attributes:
        values: Dictionary mapping field names to their content
        tags: Optional list of tags for this card
    """
    values: dict[str, str] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)


@dataclass
class Deck:
    """Represents a complete flashcard deck.

    Attributes:
        name: Deck name (required)
        fields: List of field definitions
        cards: List of cards
        tags: Optional list of tags for the deck
    """
    name: str
    fields: list[Field] = field(default_factory=list)
    cards: list[Card] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
