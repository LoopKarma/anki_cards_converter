Updated Plan: Python Flashcard to AlgoApp XML Translator

  1. Core Data Models

  - Field class - represents field definitions (text, rich-text, markdown, code, tts, tex, japanese, chinese, media)
  - Card class - represents individual flashcard with field values and optional tags
  - Deck class - container with name, tags, field definitions, and cards

  2. JSON Input Parser

  - Parse JSON deck definitions
  - Validate required fields
  - Support all field types from the spec

  3. XML Generator Module

  - Generate XML structure following the spec:
    - <deck> root with name/tags attributes
    - <fields> section with field type definitions
    - <cards> section with card content
  - Handle field-specific attributes (lang, sides, furigana, pinyin, rate, etc.)

  4. Media Handler (optional)

  - Compute SHA-256 hashes for audio/image/video files
  - Create "blobs" directory structure
  - Link media to cards via id attribute

  5. Export Module

  - Output as standalone .xml file
  - Output as .zip archive (when media is included)

  6. Tests

  - JSON parsing tests
  - XML generation tests
  - Round-trip validation

  File Structure

  anki_cards/
  ├── models.py           # Deck, Card, Field dataclasses
  ├── json_parser.py      # JSON to models conversion
  ├── xml_builder.py      # XML generation logic
  ├── media.py            # SHA-256 hashing, blob handling
  ├── exporter.py         # .xml and .zip output
  ├── main.py             # CLI or example usage
  ├── examples/
  │   └── sample_deck.json
  └── tests/
      ├── test_json_parser.py
      └── test_xml_builder.py

  Example JSON Format

  {
    "name": "Spanish Vocabulary",
    "tags": ["language", "spanish"],
    "fields": [
      {"name": "Front", "type": "text", "lang": "en-US", "sides": "10"},
      {"name": "Back", "type": "text", "lang": "es-ES", "sides": "01"},
      {"name": "Example", "type": "markdown", "sides": "01"}
    ],
    "cards": [
      {
        "tags": ["verbs"],
        "values": {
          "Front": "to eat",
          "Back": "comer",
          "Example": "**Yo como** una manzana."
        }
      },
      {
        "tags": ["nouns"],
        "values": {
          "Front": "house",
          "Back": "casa",
          "Example": "La **casa** es grande."
        }
      }
    ]
  }

  Extended JSON Example (with more field types)

  {
    "name": "Programming Concepts",
    "tags": ["programming", "python"],
    "fields": [
      {"name": "Question", "type": "text", "lang": "en-US", "sides": "10"},
      {"name": "Answer", "type": "rich-text", "lang": "en-US", "sides": "01"},
      {"name": "Code", "type": "code", "lang": "python", "sides": "01"},
      {"name": "Formula", "type": "tex", "sides": "01"}
    ],
    "cards": [
      {
        "values": {
          "Question": "What is a list comprehension?",
          "Answer": "A <b>concise</b> way to create lists in Python",
          "Code": "squares = [x**2 for x in range(10)]",
          "Formula": "O(n)"
        }
      }
    ]
  }
