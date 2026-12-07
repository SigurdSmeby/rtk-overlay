# RTK Overlay

An Anki add-on that shows a panel beside each card with help for every kanji in the word:

- the **RTK keyword** (from *Remembering the Kanji*) and other names
- its **parts** as a tree: 朝 → 月 + mist → 十 + 早 → …
- **stories** to remember it by
- kanji in your own words that are **easy to mix up** with it

All kanji data is stored in the add-on. Your decks are only read, never changed.

## Install

Put this folder in Anki's add-on folder as `rtk_overlay`, then restart Anki. On Linux:

```sh
git clone git@github.com:SigurdSmeby/rtk-overlay.git ~/.local/share/Anki2/addons21/rtk_overlay
```

Built for and tested with Anki 26.09 (Python 3.13).

## The panel

It appears on cards with a field named `Word`, or `Kanji` if there is no `Word`. You can choose another field per deck in the settings.

| Click | What happens |
|---|---|
| RTK (top) | opens or closes the panel |
| a kanji or part | looks it up in the search window |
| `story` | shows the stories for that part |
| `+ parts` | shows deeper parts, if the settings limit the levels |
| a story | makes it a favorite, so it is shown first |
| ✎ | your own story, names and parts |

In stories, the kanji's main name is orange and the names of its parts are blue.

## Search

**Tools > RTK search…** or **Ctrl+Shift+K**. Type a word (解く, とく), a kanji or part (解, 氵) or an English name (water, Socrates). It shows where a part is used and which of your words have it.

## Settings

**Tools > RTK Overlay settings…**: panel size and side, text size, number of stories, levels of parts, when the panel opens, which field each deck uses, and dev mode.

## Changing the data

- **Pencil (✎):** type parts separated by spaces, only the direct ones: `亠 𠃊`, or `木×2` for two of the same. Use `_` for spaces in a name: `bag_of_rice`.
- **Dev mode:** click a part to replace or remove it, or to change only its symbol. Click a name to switch it between white and gray, and a word in a story to change its color. `revert` undoes it. The `dev: on/off` button switches to the normal view.
- **`user_files/fixes.txt`:** one correction per line, such as `亡 = 亠 𠃊`. Restart Anki afterwards.

A change to a part applies everywhere that part is used.

## Files

| File | What it is |
|---|---|
| `__init__.py` | the panel, settings and dev mode |
| `search.py` | the search window |
| `edit.py` | the pencil window |
| `words.py` | reads your words and finds similar kanji |
| `stories.json` | keyword, stories and direct parts of each kanji |
| `radicals.json` | radicals, their other forms and extra names |
| `shapes.json` | SVG drawings for parts that have no character |
| `user_files/my_edits.json` | your own changes |
| `user_files/dev_log.jsonl` | log of every change made in dev mode |
| `tools/` | tests and scripts for checking the data |

The exact data formats are described at the top of `__init__.py`.

## Tests and the review page

Never run these on your real Anki folder: some of them write files. Make a test folder with

- `addons21/rtk_overlay`: a copy of this add-on, without `my_edits.json` and `dev_log.jsonl`
- `User 1/collection.anki2`: a copy of your collection

Then, with Python 3.13, from this folder:

```sh
export QT_QPA_PLATFORM=offscreen
ANKI=/usr/local/share/anki/app_packages   # Anki's own Python packages
TEST=/path/to/test/folder
OUT=/path/to/output/folder

python3.13 tools/shapes_test.py $ANKI $TEST $OUT/shapes.html
python3.13 tools/forms_test.py  $ANKI $TEST $OUT/forms.html
python3.13 tools/edits_test.py  $ANKI $TEST $OUT/a.html tools/strokes.py $OUT/edits.html
python3.13 tools/search_test.py $ANKI $TEST $OUT/a.html tools/strokes.py $OUT/search.html
```

`review.html` is one page with every kanji and part, where you can mark wrong ones and copy the list. It opens with only the suspicious ones: kanji and parts whose own direct parts don't add up to the right number of strokes. Click a kanji or part to read its stories. To build it, unpack the `main` zip from the [KanjiVG releases](https://github.com/KanjiVG/kanjivg/releases) and run:

```sh
python3.13 tools/review.py $ANKI $TEST /path/to/kanjivg/kanji tools/strokes.py user_files/review.html
```

## Sources

- Structure: [the-kanji-map](https://github.com/gabor-kovacs/the-kanji-map), built on [KanjiVG](https://kanjivg.tagaini.net) (CC BY-SA 3.0), corrected by hand
- Names and stories: [rtk-search](https://github.com/hochanh/rtk-search)
- Drawings: [GlyphWiki](https://glyphwiki.org) and strokes from KanjiVG (CC BY-SA 3.0)

*Remembering the Kanji* is by James W. Heisig. The stories were written by other learners, and some are crude. Check the rights to the names and stories before making this repo public.
