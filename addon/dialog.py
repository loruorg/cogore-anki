from aqt import mw
from aqt.operations import CollectionOp, QueryOp
from aqt.qt import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QLabel,
    Qt,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    qconnect,
)
from aqt.utils import openLink, tooltip

from .decks import add, download, installed, outdated
from .site import SITE, Deck, read_decks


class DeckDialog(QDialog):
    """All decks of the site, with a box for each one that the collection does not have."""

    def __init__(self, decks: list[Deck]):
        super().__init__(mw)
        self.setWindowTitle("Cogore Decks")
        self.resize(680, 560)
        have = installed(mw.col)
        changed = {deck.id for deck in outdated(mw.col, decks)}
        self.rows: list[tuple[Deck, QTreeWidgetItem]] = []
        self.list = QTreeWidget()
        self.list.setHeaderLabels(["Deck", "Cards", "State"])
        self.list.setRootIsDecorated(False)
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        for deck in decks:
            state = "Update" if deck.id in changed else "Added" if deck.id in have else ""
            row = QTreeWidgetItem([deck.title, str(deck.cards), state])
            row.setToolTip(0, deck.summary)
            row.setTextAlignment(1, Qt.AlignmentFlag.AlignRight)
            row.setCheckState(
                0, Qt.CheckState.Checked if deck.id in changed else Qt.CheckState.Unchecked
            )
            self.list.addTopLevelItem(row)
            self.rows.append((deck, row))
        self.list.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        buttons = QDialogButtonBox()
        self.add_button = buttons.addButton("Add Decks", QDialogButtonBox.ButtonRole.AcceptRole)
        site_button = buttons.addButton("Open Cogore", QDialogButtonBox.ButtonRole.HelpRole)
        buttons.addButton(QDialogButtonBox.StandardButton.Close)
        qconnect(site_button.clicked, lambda: openLink(f"{SITE}/courses"))
        qconnect(buttons.accepted, self.accept)
        qconnect(buttons.rejected, self.reject)
        qconnect(self.list.itemChanged, lambda *_: self.count())
        layout = QVBoxLayout(self)
        intro = QLabel("Each deck has the review cards of one course. Updates keep your schedule.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        layout.addWidget(self.list)
        layout.addWidget(buttons)
        self.count()

    def chosen(self) -> list[Deck]:
        return [deck for deck, row in self.rows if row.checkState(0) == Qt.CheckState.Checked]

    def count(self) -> None:
        self.add_button.setEnabled(bool(self.chosen()))

    def accept(self) -> None:
        super().accept()
        fetch(self.chosen())


def fetch(decks: list[Deck]) -> None:
    """Downloads in the background, then adds all decks as one step that Undo takes back."""

    def save(packages):
        def work(col):
            undo = col.add_custom_undo_entry("Add Cogore Decks")
            for deck, package in packages:
                add(col, deck, package)
            return col.merge_undo_entries(undo)

        cards = sum(deck.cards for deck in decks)
        names = f"{len(decks)} deck{'' if len(decks) == 1 else 's'}"
        CollectionOp(mw, work).success(
            lambda _: tooltip(f"{names} added, {cards} cards.", parent=mw)
        ).run_in_background()

    QueryOp(
        parent=mw, op=lambda _: download(decks), success=save
    ).without_collection().with_progress("Downloading Cogore decks").run_in_background()


def show() -> None:
    QueryOp(
        parent=mw, op=lambda _: read_decks(), success=lambda decks: DeckDialog(decks).exec()
    ).without_collection().with_progress("Reading the Cogore decks").run_in_background()


def check_updates() -> None:
    """Once per profile start. A learner with no Cogore deck makes no request."""
    if not installed(mw.col):
        return

    def tell(decks: list[Deck]) -> None:
        changed = outdated(mw.col, decks)
        if changed:
            tooltip(
                f"Cogore has new cards for {len(changed)} of your decks. Open Tools, Cogore Decks.",
                period=6000,
                parent=mw,
            )

    QueryOp(parent=mw, op=lambda _: read_decks(), success=tell).failure(
        lambda _: None
    ).without_collection().run_in_background()
