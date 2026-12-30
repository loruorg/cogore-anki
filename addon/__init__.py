"""Cogore decks in Anki: Tools, Cogore Decks."""

from aqt import gui_hooks, mw
from aqt.qt import QAction, qconnect

from .dialog import check_updates, show

action = QAction("Cogore Decks...", mw)
qconnect(action.triggered, show)
mw.form.menuTools.addAction(action)
gui_hooks.profile_did_open.append(check_updates)
