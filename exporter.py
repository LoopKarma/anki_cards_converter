"""Export functionality for saving decks as XML or ZIP files."""

import hashlib
import zipfile
from pathlib import Path
from typing import Optional, Union

from models import Deck
from xml_builder import deck_to_xml_string


def export_to_xml(
    deck: Deck,
    output_path: Union[str, Path],
    pretty: bool = True,
) -> Path:
    """Export a deck to an XML file.

    Args:
        deck: Deck object to export
        output_path: Path for the output XML file
        pretty: Whether to format the output with indentation

    Returns:
        Path to the created XML file
    """
    path = Path(output_path)
    xml_content = deck_to_xml_string(deck, pretty=pretty)
    path.write_text(xml_content, encoding="utf-8")
    return path


def compute_sha256(file_path: Union[str, Path]) -> str:
    """Compute SHA-256 hash of a file.

    Args:
        file_path: Path to the file

    Returns:
        Hexadecimal SHA-256 hash string
    """
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def export_to_zip(
    deck: Deck,
    output_path: Union[str, Path],
    media_files: Optional[dict[str, Union[str, Path]]] = None,
    pretty: bool = True,
) -> Path:
    """Export a deck to a ZIP file with optional media.

    Args:
        deck: Deck object to export
        output_path: Path for the output ZIP file
        media_files: Optional dict mapping field values to media file paths.
                     Media files will be placed in 'blobs/' directory with
                     SHA-256 hash as filename.
        pretty: Whether to format the XML with indentation

    Returns:
        Path to the created ZIP file
    """
    path = Path(output_path)
    xml_content = deck_to_xml_string(deck, pretty=pretty)

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        # Add the deck XML
        zf.writestr("deck.xml", xml_content)

        # Add media files if provided
        if media_files:
            for _field_value, media_path in media_files.items():
                media_path = Path(media_path)
                if media_path.exists():
                    file_hash = compute_sha256(media_path)
                    blob_path = f"blobs/{file_hash}"
                    zf.write(media_path, blob_path)

    return path


def convert_json_to_xml(
    json_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
    as_zip: bool = False,
    pretty: bool = True,
) -> Path:
    """Convenience function to convert a JSON file directly to XML or ZIP.

    Args:
        json_path: Path to the input JSON file
        output_path: Path for the output file. If None, uses the same
                     name as input with .xml or .zip extension.
        as_zip: Whether to output as ZIP instead of XML
        pretty: Whether to format the XML with indentation

    Returns:
        Path to the created output file
    """
    from json_parser import parse_json_file

    json_path = Path(json_path)
    deck = parse_json_file(json_path)

    if output_path is None:
        extension = ".zip" if as_zip else ".xml"
        output_path = json_path.with_suffix(extension)

    if as_zip:
        return export_to_zip(deck, output_path, pretty=pretty)
    else:
        return export_to_xml(deck, output_path, pretty=pretty)
