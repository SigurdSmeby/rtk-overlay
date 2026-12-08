# Tests and the review page

Never run these on your real Anki folder: some of them write files. Make a test folder with

- `addons21/rtk_overlay`: a copy of this add-on, without `my_edits.json`, `my_stories.json` and `dev_log.jsonl`
- `User 1/collection.anki2`: a copy of your collection

Then, with Python 3.13, from the add-on folder (not `tools`):

```sh
export QT_QPA_PLATFORM=offscreen
ANKI=/usr/local/share/anki/app_packages   # Anki's own Python packages
TEST=/path/to/test/folder
OUT=/path/to/output/folder

python3.13 tools/shapes_test.py $ANKI $TEST $OUT/shapes.html
python3.13 tools/forms_test.py  $ANKI $TEST $OUT/forms.html
python3.13 tools/frequency_test.py $ANKI $TEST $OUT/frequency.html
python3.13 tools/edits_test.py  $ANKI $TEST $OUT/a.html tools/strokes.py $OUT/edits.html
python3.13 tools/decks_test.py  $ANKI $TEST $OUT/a.html tools/strokes.py $OUT/decks.html
python3.13 tools/search_test.py $ANKI $TEST $OUT/a.html tools/strokes.py $OUT/search.html
```

`review.html` is one page with every kanji and part, where you can mark wrong ones and copy the list. It opens with only the suspicious ones: kanji and parts whose own direct parts don't add up to the right number of strokes. Click a kanji or part to read its stories. To build it, unpack the `main` zip from the [KanjiVG releases](https://github.com/KanjiVG/kanjivg/releases) and run:

```sh
python3.13 tools/review.py $ANKI $TEST /path/to/kanjivg/kanji tools/strokes.py user_files/review.html
```

To make the file for AnkiWeb, run `./make_ankiaddon.sh` in the add-on folder. It needs `zip` and puts the file in `~/Repos`, or where you say: `./make_ankiaddon.sh /path/to/rtk_overlay.ankiaddon`.
