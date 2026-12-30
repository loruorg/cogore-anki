# Cogore for Anki

Add decks on transformers, distributed training, GPUs, inference, RL and system design to Anki, and keep them
current.

![The deck list of the add-on in Anki](https://raw.githubusercontent.com/loruorg/cogore-anki/main/store/decks.png)

[Cogore](https://cogore.com) is a free, open source study system for AI and systems engineers. Each of its courses
has one deck with the review cards of its lessons. Formulas show as math, and each answer links to the lesson.

## Install

The add-on needs Anki 24.6 or later on a computer. AnkiMobile and AnkiDroid get the decks when you sync.

1. Download `cogore.ankiaddon` from the [latest release](https://github.com/loruorg/cogore-anki/releases/latest).
2. In Anki, open **Tools**, then **Add-ons**, then **Install from file...** and choose the file.
3. Restart Anki and open **Tools**, then **Cogore Decks...**

Tick the courses and select **Add Decks**. You can also download [single decks](https://cogore.com/decks) and
import them without the add-on.

## Updates

When a deck has changed cards, Anki tells you at the start and the list shows **Update**. An update changes the text
of a card and keeps its due date and its history. One **Undo** takes back all decks that you added together.

## Privacy

The add-on downloads the list of decks and the files that you choose from cogore.com. With a Cogore deck in your
collection, it reads the list again at each start of Anki. It sends nothing about you or your reviews.

## Develop

```sh
uv run pytest
uv run ruff check && uv run ruff format --check
python3 build.py
```

The tests start Anki without a screen and read the decks from cogore.com. `COGORE_SITE=/path/to/apps/web/dist`
reads them from a build of the [Cogore site](https://github.com/loruorg/cogore).

[The guide](https://cogore.com/guides/anki-decks) has each step. Questions go to
[Discord](https://discord.gg/K24QTg5nsn) or the [issues](https://github.com/loruorg/cogore-anki/issues).

## Star History

<a href="https://gitdebt.com/loruorg/cogore-anki?ref=readme">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.gitdebt.com/api/repos/loruorg/cogore-anki/chart.svg?theme=dark&animate=1" />
    <img alt="Cumulative GitHub stars for loruorg/cogore-anki over time" src="https://api.gitdebt.com/api/repos/loruorg/cogore-anki/chart.svg?theme=light&animate=1" />
  </picture>
</a>

## Contributors

<a href="https://gitdebt.com/loruorg/cogore-anki?ref=readme">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.gitdebt.com/api/repos/loruorg/cogore-anki/stats/contributors.svg?theme=dark&animate=1" />
    <img alt="Everyone who has landed commits in loruorg/cogore-anki, ranked by commit count" src="https://api.gitdebt.com/api/repos/loruorg/cogore-anki/stats/contributors.svg?theme=light&animate=1" />
  </picture>
</a>

## License

MIT
