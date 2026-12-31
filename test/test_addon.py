"""Runs the add-on in Anki without a screen, with the deck files of a site build.

`COGORE_SITE` names the folder of the build. Without it, the tests read cogore.com.
"""

import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--no-sandbox --disable-gpu")

import aqt
from aqt.qt import Qt, QTimer

ADDON = Path(__file__).resolve().parent.parent / "addon"


@pytest.fixture(scope="module")
def mw(tmp_path_factory):
    base = tmp_path_factory.mktemp("anki")
    addons = base / "addons21"
    addons.mkdir()
    (addons / "cogore").symlink_to(ADDON)
    from anki.lang import set_lang
    from aqt.main import AnkiQt
    from aqt.profiles import ProfileManager

    manager = ProfileManager(base)
    manager.setupMeta()
    manager.setLang("en_US")
    manager.create("test")
    manager.db.commit()
    set_lang("en_US")
    with pytest.MonkeyPatch.context() as patch:
        # An old Anki tells about a new version in a window that waits for a click.
        patch.setattr(AnkiQt, "setup_auto_update", lambda *_: None)
        app = aqt._run(["anki", "-b", str(base), "-p", "test", "-l", "en_US"], exec=False)
        wait(lambda: aqt.mw.col is not None and aqt.mw.state == "deckBrowser")
        yield aqt.mw
        # Anki's own exit deletes the web pages before the app. In another order, Qt crashes.
        aqt.mw.unloadProfileAndExit()
        app.exec()


def wait(done, seconds=60):
    from aqt.qt import QEventLoop

    loop = QEventLoop()
    tick = QTimer()
    tick.timeout.connect(lambda: done() and loop.quit())
    tick.start(50)
    stop = QTimer()
    stop.setSingleShot(True)
    stop.timeout.connect(loop.quit)
    stop.start(seconds * 1000)
    if not done():
        loop.exec()
    assert done(), "Anki did not get there in time"


@pytest.fixture(scope="module")
def site(mw):
    module = sys.modules["cogore.site"]
    folder = os.environ.get("COGORE_SITE")
    if folder:
        module._get = lambda url: Path(folder, urlsplit(url).path[1:]).read_bytes()
    return module


def choose(mw, dialog_module, site, names):
    dialog = dialog_module.DeckDialog(site.read_decks())
    for deck, row in dialog.rows:
        row.setCheckState(0, Qt.CheckState.Checked if deck.id in names else Qt.CheckState.Unchecked)
    assert dialog.add_button.isEnabled() == bool(names)
    return dialog


def test_menu(mw):
    assert "Cogore Decks..." in [action.text() for action in mw.form.menuTools.actions()]


def test_add_update_and_undo(mw, site):
    dialog_module = sys.modules["cogore.dialog"]
    decks_module = sys.modules["cogore.decks"]
    all_decks = {deck.id: deck for deck in site.read_decks()}
    assert len(all_decks) >= 25
    first, second = all_decks["ml-math"], all_decks["architecture"]

    choose(mw, dialog_module, site, {first.id, second.id}).accept()
    wait(lambda: len(decks_module.installed(mw.col)) == 2)
    assert mw.col.note_count() == first.cards + second.cards
    names = {deck.name for deck in mw.col.decks.all_names_and_ids()}
    assert {"Cogore", f"Cogore::{first.title}", f"Cogore::{second.title}"} <= names
    assert (
        len(mw.col.models.all_names_and_ids())
        - len([m for m in mw.col.models.all_names_and_ids() if m.name != "Cogore"])
        == 1
    )

    # A review stays after an update, and an update adds no second copy.
    card = mw.col.get_card(mw.col.find_cards("deck:Cogore::*")[0])
    card.type = card.queue = 2
    card.ivl, card.reps, card.due = 30, 4, mw.col.sched.today + 30
    mw.col.update_card(card)
    note = card.note()
    front = note["Front"]
    note["Front"] = "old text"
    note.flush()
    mw.col.db.execute("update notes set mod = 1 where id = ?", note.id)
    mw.col.set_config(decks_module.KEY, {first.id: "old", second.id: second.version})
    old = [deck for deck in (first, second) if deck.id == "ml-math"]
    assert decks_module.outdated(mw.col, [first, second]) == old
    for deck in (first, second):
        decks_module.add(mw.col, deck, site.read_package(deck))
    assert mw.col.note_count() == first.cards + second.cards
    again = mw.col.get_card(card.id)
    assert (again.ivl, again.reps) == (30, 4)
    assert again.note()["Front"] == front
    assert decks_module.outdated(mw.col, [first, second]) == []


def test_one_undo_takes_back_new_decks(mw, site):
    dialog_module = sys.modules["cogore.dialog"]
    decks_module = sys.modules["cogore.decks"]
    before = mw.col.note_count()
    choose(mw, dialog_module, site, {"agents"}).accept()
    wait(lambda: "agents" in decks_module.installed(mw.col))
    wait(lambda: mw.col.undo_status().undo == "Add Cogore Decks")
    assert mw.col.note_count() > before
    mw.col.undo()
    assert mw.col.note_count() == before
    assert "agents" not in decks_module.installed(mw.col)


def test_cards_render(mw):
    math = [
        mw.col.get_card(cid)
        for cid in mw.col.find_cards("deck:Cogore::*")
        if "\\(" in mw.col.get_card(cid).question()
    ]
    assert math, "no card has a formula"
    for card in math[:50]:
        assert "$" not in card.question().replace("\\$", "")
        assert "https://cogore.com/lessons/" in card.answer()


def test_only_the_site_is_read():
    site = sys.modules["cogore.site"]
    source = (ADDON / "site.py").read_text()
    fresh = {}
    exec(compile(source.replace("@dataclass(frozen=True)", "@dataclass"), "site.py", "exec"), fresh)
    with pytest.raises(ValueError):
        fresh["_get"]("https://example.com/decks.json")
    assert json.dumps(site.SITE) == '"https://cogore.com"'
