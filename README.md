# Anki Cards

Convert flashcard JSON files to AlgoApp XML format.

## Installation

```bash
poetry install
```

## Usage

```bash
# Convert JSON to XML
poetry run python main.py deck.json

# Specify output file
poetry run python main.py deck.json -o output.xml

# Export as ZIP (for decks with media)
poetry run python main.py deck.json -z

# Compact output
poetry run python main.py deck.json --no-pretty
```

## JSON Format

```json
{
  "name": "Deck Name",
  "tags": ["optional", "tags"],
  "fields": [
    {"name": "Front", "type": "text", "lang": "en-US", "sides": "10"},
    {"name": "Back", "type": "text", "lang": "es-ES", "sides": "01"}
  ],
  "cards": [
    {
      "tags": ["card-tag"],
      "values": {
        "Front": "Question",
        "Back": "Answer"
      }
    }
  ]
}
```

### Field Types

| Type | Attributes |
|------|------------|
| `text` | `lang`, `sides` |
| `rich-text` | `lang`, `sides` |
| `markdown` | `sides` |
| `code` | `lang` (programming language), `sides` |
| `tex` | `sides` |
| `tts` | `lang`, `rate`, `sides` |
| `japanese` | `furigana` (hint/always/back/off), `sides` |
| `chinese` | `pinyin` (hint/always/back/off), `lang`, `sides` |

### Sides

- `"10"` - show on front only
- `"01"` - show on back only
- `"11"` - show on both sides

## Running Tests

```bash
poetry run pytest
```
