"""The public deck files of cogore.com. Nothing about the learner is sent."""

import json
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

SITE = "https://cogore.com"
AGENT = "Cogore for Anki (+https://github.com/loruorg/cogore-anki)"


@dataclass(frozen=True)
class Deck:
    id: str
    title: str
    summary: str
    cards: int
    file: str
    version: str


def _get(url: str) -> bytes:
    if urlsplit(url)[:2] != urlsplit(SITE)[:2]:
        raise ValueError(f"{url} is not a file of cogore.com.")
    try:
        with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=30) as response:
            return response.read()
    except HTTPError as error:
        raise ConnectionError(f"cogore.com answered {error.code}. Try again later.") from error
    except URLError as error:
        raise ConnectionError(
            "Cannot reach cogore.com. Check your connection and try again."
        ) from error


def read_decks() -> list[Deck]:
    names = Deck.__dataclass_fields__
    return [
        Deck(**{name: row[name] for name in names})
        for row in json.loads(_get(f"{SITE}/decks.json"))
    ]


def read_package(deck: Deck) -> bytes:
    return _get(deck.file)
