# Cogore for Anki

The add-on reads `decks.json` and `/decks/<course>.apkg` of cogore.com. The site makes them in loruorg/cogore
(`apps/web/src/features/review/decks.ts`).

- `addon/site.py` reads the site, `addon/decks.py` changes the collection, `addon/dialog.py` is the window.
- Anki matches notes by GUID, so an update must keep the schedule. `test/test_addon.py` checks it.
- Never send anything about the learner. Without a Cogore deck in the collection, make no request at the start.

Before a push: `uv run ruff check`, `uv run ruff format --check` and `uv run pytest`.

Release: raise `human_version` in `addon/manifest.json` and `version` in `pyproject.toml`, push, run
`python3 build.py`, then make a GitHub release `vX.Y.Z` with `cogore.ankiaddon`.
