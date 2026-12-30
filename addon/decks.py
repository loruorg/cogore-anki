"""Adds and updates decks in a collection. This part needs no window."""

import tempfile
from pathlib import Path

from anki.collection import (
    Collection,
    ImportAnkiPackageOptions,
    ImportAnkiPackageRequest,
    ImportLogWithChanges,
)
from anki.import_export_pb2 import ImportAnkiPackageUpdateCondition

from .site import Deck, read_package

# Synced with the collection, so each device knows which decks to keep current.
KEY = "cogoreDecks"


def installed(col: Collection) -> dict[str, str]:
    """The version of each deck in this collection, by deck ID."""
    return col.get_config(KEY, {})


def outdated(col: Collection, decks: list[Deck]) -> list[Deck]:
    have = installed(col)
    return [deck for deck in decks if have.get(deck.id, deck.version) != deck.version]


def add(col: Collection, deck: Deck, package: bytes) -> ImportLogWithChanges:
    """Anki matches each note by its ID, so an update keeps the schedule of the card."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder, f"{deck.id}.apkg")
        path.write_bytes(package)
        log = col.import_anki_package(
            ImportAnkiPackageRequest(
                package_path=str(path),
                options=ImportAnkiPackageOptions(
                    update_notes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
                    update_notetypes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
                    with_scheduling=False,
                    with_deck_configs=False,
                ),
            )
        )
    # Undoable, so that one Undo takes back the cards and this mark together.
    col.set_config(KEY, {**installed(col), deck.id: deck.version}, undoable=True)
    return log


def download(decks: list[Deck]) -> list[tuple[Deck, bytes]]:
    return [(deck, read_package(deck)) for deck in decks]
