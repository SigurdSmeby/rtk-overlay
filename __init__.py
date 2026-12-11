"""Show RTK keyword, parts and stories for the word's kanji beside each card.

All kanji data is in the add-on; only your own words are read from your decks.
stories.json: {kanji: [keyword, [stories], [[direct part, [RTK names]], ...]]}
A shape without a character has part "" and its own entry under its first RTK name.
radicals.json: forms {any form of a radical: [main form, meaning]}, e.g. 氵 -> [水, water];
also {kanji: [keywords from other RTK editions]};
spelled {kanji: [other ways the stories write the keyword]}, only used to color it;
written {name of a part: [other ways the stories write it]}, e.g. spiderman: spider-man;
second {part: the other name the stories use most, or their main character for it}, e.g. 言: Socrates.
shapes.json: {first RTK name of a shape without a character: its drawing, an <svg>}, filled ones from glyphwiki.org (free to use),
ones with a stroke cut from KanjiVG kanji (CC BY-SA 3.0).
Sources: structure from github.com/gabor-kovacs/the-kanji-map (built on KanjiVG, CC BY-SA 3.0), checked by
stroke count and completed by hand; names and stories from github.com/hochanh/rtk-search.
"""
import json
import os
import re
import time
from functools import cache
from html import escape
from pathlib import Path

from anki.utils import strip_html
from aqt import gui_hooks, mw
from aqt.qt import (
    QAbstractItemView,
    QAction,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    Qt,
    QTimer,
)
from aqt.utils import askUser

from .frequency import SOURCE, WORD_LISTS, kanji_tag, word_rows

AUTOMATIC_FIELDS = ("Word", "Kanji")  # the first one a note has
ANSWER_FIELDS = ("Kanji", "Radical")  # here the panel is the answer itself
# Your own cloze support, kept out of git: used only when private/cloze.py is there.
if (Path(__file__).parent / "private" / "cloze.py").exists():
    from .private import cloze
else:
    cloze = None
OPEN_KEY = "rtk_overlay_open"  # kept in the Anki profile, so it survives restarts
WORD_KEY = "rtk_overlay_word_open"  # same, for the separate box with the word
DEV_KEY = "rtk_overlay_dev_view"  # same: which view the dev button was left in
RTK = {}  # filled by load_data()
_info = json.loads((Path(__file__).parent / "radicals.json").read_text(encoding="utf8"))
RADICALS, ALSO, SPELLED = (_info[k] for k in ("forms", "also", "spelled"))
WRITTEN, SECOND = _info["written"], _info["second"]
SHAPES = json.loads((Path(__file__).parent / "shapes.json").read_text(encoding="utf8"))
COLORS = ("main", "part", "")  # in a story: its main name, a name of one of its parts, no color
TOO_COMMON = set("of in by if so from to i my you some have be leave past down far air".split())  # part names never colored

USER_FILES = Path(__file__).parent / "user_files"  # Anki keeps this folder when an add-on updates
FIXES = USER_FILES / "fixes.txt"
EDITS_FILE = USER_FILES / "my_edits.json"
STORIES_FILE = USER_FILES / "my_stories.json"  # the PERSONAL part of the edits: not in git and not in the log
PERSONAL = {"story", "favorites"}
LOG_FILE = USER_FILES / "dev_log.jsonl"  # every edit made in dev mode, one JSON object per line
# Made with the pencil button and in dev mode, only what changed: {kanji or part: {"story": text, "favorites": [stories, newest first], "names": [names], "white": how many of them are white,
# "shades": {name moved or added in dev mode: "white" or "gray"},
# "parts": "亠 𠃊", "symbol": character to show, "colors": {word in its stories: one of COLORS}}}
EDITS = {}
# Changes everyone gets, same format without stories. Your own edits of a kanji replace these, except stories and favorites
BASE = json.loads((Path(__file__).parent / "defaults.json").read_text(encoding="utf8"))
PART_NAMES = {}  # every RTK name a part goes by, in any kanji


def set_parts(char, text):
    """Give a kanji new direct parts, written as 亠 𠃊 or 木×2; a shape without a character by name, with _ for spaces."""
    kept = {glyph: names for glyph, names in RTK.get(char, ["", [], []])[2] if glyph}
    new = []
    for item in text.split():
        glyph, _, times = item.partition("×")
        if len(glyph) == 1:
            names = kept.get(glyph) or next((n for _, _, ps in RTK.values() for g, n in ps if g == glyph), None)
            names = names if names is not None else [RTK.get(glyph, [""])[0] or glyph]
        else:
            names, glyph = [glyph.replace("_", " ")], ""
        new.append([glyph, [n for n in names if n[0] != "×"] + ([f"×{times}"] if times else [])])
    RTK.setdefault(char, ["", [], []])[2] = new


def parts_text(char):
    """The direct parts of a kanji, written the way set_parts reads them."""
    return " ".join(
        (glyph or names[0].replace(" ", "_")) + next((n for n in names if n[0] == "×"), "")
        for glyph, names in RTK.get(char, ["", [], []])[2]
    )


def apply_fixes(text):
    """fixes.txt, one per line: 亡 = 亠 𠃊. Lines that don't fit are ignored."""
    for line in text.splitlines():
        char, eq, right = line.split("#")[0].partition("=")
        if eq and len(char.strip()) == 1:
            set_parts(char.strip(), right)


def load_data():
    """The stored data with your changes on top. Run again after an edit, so it changes the dicts in place."""
    RTK.clear()
    RTK.update(json.loads((Path(__file__).parent / "stories.json").read_text(encoding="utf8")))
    if FIXES.exists():
        apply_fixes(FIXES.read_text(encoding="utf8"))
    for char, edit in EDITS.items():
        if not edit.keys() & {"parts", *PERSONAL}:  # names and colors don't need an entry
            continue
        entry = RTK.setdefault(char, ["", [], []])
        if "parts" in edit:
            set_parts(char, edit["parts"])
        first = [s for s in edit.get("favorites", ()) if s in entry[1]]
        own = [edit["story"]] if edit.get("story") else []
        entry[1][:] = own + first + [s for s in entry[1] if s not in first]
    color_pattern.cache_clear()
    PART_NAMES.clear()
    for _, _, parts in RTK.values():
        for glyph, names in parts:
            PART_NAMES.setdefault(glyph or names[0], {}).update(dict.fromkeys(n for n in names if n[0] != "×"))


def read_edits():
    """Your edits from disk. A damaged file is set aside, so the next save can't overwrite it."""
    mixed = False  # until December 2026 everything was in my_edits.json
    EDITS.update(json.loads(json.dumps(BASE)))  # a copy, so edits can't change BASE
    for file in (STORIES_FILE, EDITS_FILE):
        if not file.exists():
            continue
        try:
            saved = {char: edit for char, edit in json.loads(file.read_text(encoding="utf8")).items() if isinstance(edit, dict)}
        except (ValueError, AttributeError):
            os.replace(file, file.with_suffix(".broken.json"))
            continue
        for char, edit in saved.items():
            old = EDITS.get(char, {})
            EDITS[char] = (own(old) if edit.keys() - PERSONAL else old) | edit
            mixed |= file == EDITS_FILE and bool(edit.keys() & PERSONAL)
    if mixed:
        write_edits(EDITS)


def write_edits(edits):
    """Your stories and favorites in one file, all other changes in the other."""
    USER_FILES.mkdir(exist_ok=True)
    for file, personal in ((STORIES_FILE, True), (EDITS_FILE, False)):  # stories first, so moving them can't lose any
        part = {char: {k: v for k, v in edit.items() if (k in PERSONAL) == personal} for char, edit in edits.items()}
        part = {char: edit for char, edit in part.items() if personal or edit != BASE.get(char, {})}  # the defaults aren't yours
        temporary = file.with_suffix(".tmp")
        temporary.write_text(json.dumps({c: e for c, e in part.items() if e}, ensure_ascii=False, indent=1), encoding="utf8")
        os.replace(temporary, file)


def snapshot(char):
    edit = EDITS.get(char, {})
    extra = {key: edit.get(key, "") for key in ("names", "white", "shades", "symbol", "colors")}
    return {"parts": parts_text(char)} | extra


def save_edit(char, edit, action="edit"):
    """Store the edit for one kanji ({} = back to the original) and use it right away. Dev mode also logs it."""
    before = snapshot(char)
    if not edit.keys() - PERSONAL:  # back to the original = the defaults
        edit = BASE.get(char, {}) | edit
    changed = {k: v for k, v in EDITS.items() if k != char} | ({char: edit} if edit else {})
    write_edits(changed)
    EDITS.clear()
    EDITS.update(changed)
    load_data()
    if settings()["dev_mode"]:
        after = snapshot(char)
        line = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "kanji": char, "action": action}
        changes = {k: {"before": before[k], "after": after[k]} for k in before if before[k] != after[k]}
        if changes:  # not for a story or favorite
            with LOG_FILE.open("a", encoding="utf8") as log:
                log.write(json.dumps(line | changes, ensure_ascii=False) + "\n")


def pinned(char):
    """How many stories always show: your own and your favorites."""
    edit = EDITS.get(char, {})
    return bool(edit.get("story")) + sum(s in edit.get("favorites", ()) for s in RTK.get(char, ["", []])[1])


def toggle_favorite(char, story):
    edit = EDITS.get(char, {})
    old = edit.get("favorites", [])
    new = [s for s in old if s != story] if story in old else [story, *old]
    edit = {k: v for k, v in edit.items() if k != "favorites"} | ({"favorites": new} if new else {})
    save_edit(char, edit, "favorite a story" if story in new else "remove a favorite story")
    refresh()


def spellings(name, every_form=False):
    """Regex for a name in a story: also the plural, or with every_form entices, enticed, enticing."""
    endings = "(?:['’]?s|es|d|ed|r|er|ers|or|ors|ing|ings|ly|y|ies|ied|ier|iest|est|n|en|ion|ions|ation|al|ment|ness)?"
    words = re.findall(r"[^\W_]+", re.sub(r"\(.*?(\)|$)|\[.*?\]", "", name))
    out = []
    for i, word in enumerate(words):
        stem = word[:-1] if word[-1] in "ey" else word
        if every_form and len(word) > 3:  # stop -> stopped, carry -> carried
            out.append(stem + (stem[-1] + "?" if stem[-1] in "bdglmnprt" else "") + ("[eyi]?" if stem != word else "") + endings)
        else:
            out.append(word + ("(?:['’]?s|es)?" if every_form or i == len(words) - 1 else ""))
    return r"[\W_]+".join(out)


@cache
def color_pattern(char):
    """Finds the words to color in the stories of char; the name of the group that matched is the color."""
    main = [*names_of(char)[:1], RTK.get(char, [""])[0], *ALSO.get(char, ()), *SPELLED.get(char, ())]
    found = set(names_of(char)[1:])

    def walk(level, skip=frozenset()):
        for glyph, names, children in level:
            found.update({*names_of(glyph or names[0]), *(n for n in names if n[0] != "×")} - skip)
            walk(children, {"one", "two"})  # deep inside they are seldom meant

    walk(tree(char))
    part = {x for n in found if n.lower() not in TOO_COMMON for x in [n, *WRITTEN.get(n.lower(), ())]}
    groups = {
        "own": [re.escape(word) for word in sorted(EDITS.get(char, {}).get("colors", {}), key=len, reverse=True)],
        "main": [spellings(name, every_form=True) for name in main],
        "part": [spellings(name) for name in sorted(part, key=lambda n: (-len(n), n))],  # "peg leg" before "leg"
    }
    options = "|".join(f"(?P<{group}>{'|'.join(filter(None, found))})" for group, found in groups.items() if any(found))
    return re.compile(rf"(?<!\w)(?:{options})(?!\w)", re.I) if options else None


def color_of(char, hit):
    return EDITS[char]["colors"][hit[0].lower()] if hit.lastgroup == "own" else hit.lastgroup


KANJI = re.compile(r"[㐀-䶿一-鿿豈-﫿\U00020000-\U000323AF]")  # the last range is rare ones, e.g. 𠂉

DEFAULTS = {"width": 460, "width_min": 260, "width_percent": 33, "text_size": 15, "side": "right", "stories": 2, "levels": 0, "open_only_on_answer": False, "other_forms": True, "similar": True, "word_tags": False, "kanji_tags": False, "kanji_decks_only": False, "kanji_decks": None, "kanji_frequency": True, "part_frequency": False, "word_frequency": True, "word_list": "global", "word_box": False, "word_open": True, "dev_mode": False, "dev_view": True, "fields": {}}
LIMITS = {"width": (200, 2000), "width_min": (150, 2000), "width_percent": (10, 100), "text_size": (10, 30), "stories": (-1, 4), "levels": (-1, 6)}  # stories -1 = all; levels 0 = all, -1 = none

STYLE = """<style>
#rtk-side{position:fixed;top:12px;right:12px;z-index:9999;box-sizing:border-box;width:min(clamp(var(--min),var(--pct),var(--w)),calc(100vw - 24px));
max-height:calc(100vh - 24px);display:flex;flex-direction:column;align-items:flex-end;gap:8px;pointer-events:none}
#rtk-side.left{right:auto;left:12px;align-items:flex-start}
#rtk-side>*{pointer-events:auto;width:100%}
#rtk,#rtk-word{box-sizing:border-box;overflow:auto;padding:4px 16px;border-radius:10px;text-align:left;
font-size:var(--f);line-height:1.45;background:#fff;color:#222;border:1px solid #ccc;box-shadow:0 4px 18px #0004}
#rtk{min-height:0}
#rtk-word{flex:none;max-height:35vh}
:is(#rtk,#rtk-word) summary{cursor:pointer;font-size:calc(var(--f)*.87);opacity:.6}
:is(#rtk,#rtk-word):not([open]){width:auto}
:is(#rtk,#rtk-word) section+section{border-top:1px solid #8886}
:is(#rtk,#rtk-word) section{padding:10px 0}
#rtk .k{font-size:calc(var(--f)*2.27);line-height:1.2;margin-right:10px}
:is(#rtk,#rtk-word) .kw{font-size:calc(var(--f)*1.27);font-weight:700}
:is(#rtk,#rtk-word) .p{display:flex;gap:8px;align-items:baseline}
:is(#rtk,#rtk-word) .m{flex:1}
#rtk .sub{margin-left:11px;padding-left:14px;border-left:2px solid #8885;font-size:calc(var(--f)*.9)}
#rtk .sub .g{font-size:calc(var(--f)*1.07);min-width:20px}
#rtk .t{margin-top:6px}
#rtk .g{font-size:calc(var(--f)*1.33);min-width:24px;text-align:center}
#rtk .i{width:1em;height:1em;vertical-align:-.12em;fill:currentColor}
#rtk .i path:not([stroke]){stroke:currentColor;stroke-width:6}
:is(#rtk,#rtk-word) .n{opacity:.65}
:is(#rtk,#rtk-word) .r{white-space:nowrap;font-size:calc(var(--f)*.73);padding:0 6px;border:1px solid #8888;border-radius:8px}
#rtk-word section{padding:6px 0}
:is(#rtk,#rtk-word) .fw{gap:14px}
:is(#rtk,#rtk-word) .fw .kw{flex:none;max-width:50%}
:is(#rtk,#rtk-word) .fw .p{flex-wrap:wrap;row-gap:0}
:is(#rtk,#rtk-word) .have{border-color:#2e9e5b;color:#2e7d4f}
.nightMode :is(#rtk,#rtk-word) .have{color:#7fd6a0}
:is(#rtk,#rtk-word) .f0{border-color:#2e9e5b}
:is(#rtk,#rtk-word) .f1{border-color:#3b8fd0}
:is(#rtk,#rtk-word) .f2{border-color:#d19a1c}
:is(#rtk,#rtk-word) .f3{border-color:#d9663a}
#rtk button{all:unset;cursor:pointer;white-space:nowrap;font-size:calc(var(--f)*.8);padding:0 6px;border-radius:4px;opacity:.6}
#rtk button:hover,#rtk button:focus-visible,#rtk button[aria-expanded=true]{background:#8883;opacity:1}
#rtk button.g,#rtk button.k{padding:0;opacity:1}
#rtk .c{opacity:1;font-size:calc(var(--f)*1.33);padding:1px 4px}
#rtk .e{float:right;font-size:calc(var(--f)*1.07)}
#rtk .s.own{border-color:#3fa46a;white-space:pre-line}
#rtk .s{margin-top:10px;padding:8px 12px;border-left:3px solid #5586cd;border-radius:4px;background:#8882}
#rtk .ps .s{margin:4px 0 6px;font-size:calc(var(--f)*.9)}
#rtk mark{background:none}
#rtk .main{color:#b35c00;font-weight:600}
#rtk .part{color:#1a6ca3}
.nightMode #rtk .main{color:#f5b04c}
.nightMode #rtk .part{color:#85c8f2}
#rtk .s.fav{border-color:#f2c230}
#rtk .s[data-do],#rtk .s [data-do]{cursor:pointer}
#rtk .s [data-do]:hover{outline:1px dashed #c77dff}
#rtk button.x{color:#c0392b;opacity:1}
.nightMode #rtk button.x{color:#ff8a7a}
#rtk .dev{cursor:pointer;outline:1px dashed #c77dff;outline-offset:1px;border-radius:3px}
#rtk .more{margin-top:8px}
#rtk [hidden]{display:none}
.nightMode :is(#rtk,#rtk-word){background:#2c2c2c;color:#eee;border-color:#555}
</style>"""

# Clicking must not move keyboard focus into the panel, or Space would press the button instead of showing the answer.
KEEP_FOCUS = "if (event.target.closest('button,summary')) event.preventDefault()"
ON_CLICK = "const hit = event.target.closest('[data-do]'); if (hit && !(hit.matches('.s') && String(getSelection()))) pycmd('rtk-' + hit.dataset.do)"  # selecting text in a story is not a click


def tree(char, above=()):
    """[(glyph, names, children)] for a kanji, or for the name of a shape without a character."""
    above = (*above, char)
    return [
        (glyph, names, tree(glyph or names[0], above))
        for glyph, names in RTK.get(char, ["", [], []])[2]
        if (glyph or names[0]) not in above
    ]


def story_html(stories, char, own=None, dev=False):
    """Stories with the names colored. In dev mode a click on any word changes its color."""
    def word(text, color):
        do = f' data-do="word:{escape(char)}&#9;{escape(text)}"' if dev else ""
        return f'<mark class="{color}"{do}>{escape(text)}</mark>' if color else f"<span{do}>{escape(text)}</span>"

    def uncolored(text):
        if not dev:
            return escape(text)
        bits = re.split(r"([^\W_]+(?:['’][^\W_]+)*)", text)  # odd ones are words
        return "".join(word(bit, "") if i % 2 else escape(bit) for i, bit in enumerate(bits))

    def color(story):
        pattern, out, end = color_pattern(char), "", 0
        for hit in pattern.finditer(story) if pattern else ():
            out += uncolored(story[end : hit.start()]) + word(hit[0], color_of(char, hit))
            end = hit.end()
        return out + uncolored(story[end:])

    favorites = EDITS.get(char, {}).get("favorites", ())

    def box(story):
        if story == own:
            return f'<div class="s own">{color(story)}</div>'
        is_favorite = story in favorites
        do = f'data-do="favorite:{escape(char)}&#9;{escape(story)}" title="{"Remove from favorites" if is_favorite else "Make this a favorite"}"'
        star = f'<button type="button" {do}>{"★" if is_favorite else "☆"}</button>' if dev else ""  # there a click on the text colors words
        return f'<div class="s{" fav" if is_favorite else ""}"{"" if dev else " " + do}>{color(story)}{star}</div>'

    return "".join(map(box, stories))


def next_color(char, word):
    """Dev mode: give a word in the stories of char the next color. Only words you clicked are stored."""
    word, edit = word.lower(), dict(EDITS.get(char, {}))
    colors = dict(edit.pop("colors", {}))
    hit = color_pattern(char) and color_pattern(char).fullmatch(word)
    old = color_of(char, hit) if hit else ""
    new = COLORS[(COLORS.index(old) + 1) % len(COLORS)]
    save_edit(char, edit | {"colors": colors | {word: new}}, f"color {word}: {old or 'none'} -> {new or 'none'}")
    refresh()


def symbol(part):
    """The character shown for a part: the one you chose, else its own; "" if it has none."""
    return EDITS.get(part, {}).get("symbol") or (part if len(part) == 1 else "")


def icon(part):
    """HTML for what stands in the symbol's place: the character, else the drawing; "" if it has neither."""
    return escape(symbol(part)) or SHAPES.get(part, "")


def glyph_html(glyph, kind="g"):
    """A part (g) or the main kanji (k) that you can click to look it up."""
    shown = escape(glyph) if kind == "k" and KANJI.fullmatch(glyph) else icon(glyph)
    return f'<button type="button" class="{kind}" lang="ja" data-do="find:{escape(glyph)}" title="Look up">{shown}</button>'


def toggle(label, target):
    """Button that shows or hides the part's own .target block."""
    js = (
        f"const e = this.parentNode.parentNode.querySelector(':scope > .{target}');"
        "e.hidden = !e.hidden; this.setAttribute('aria-expanded', !e.hidden)"
    )
    return f'<button type="button" aria-expanded="false" onclick="{js}">{label}</button>'


def shaded(part, white, gray):
    """The same two lists after the names you moved or added in dev mode."""
    for name, shade in EDITS.get(part, {}).get("shades", {}).items():
        if name.lower() in {n.lower() for n in (white if shade == "white" else gray)}:
            continue
        white, gray = ([n for n in side if n.lower() != name.lower()] for side in (white, gray))
        (white if shade == "white" else gray).append(name)
    return white, gray


def white_and_gray(part, names):
    """([white names], [gray names]): first the main name and the main other name, then the rest."""
    edit, second = EDITS.get(part, {}), SECOND.get(part, "")
    if edit.get("names"):
        count = edit.get("white", 1)
        return shaded(part, edit["names"][:count], edit["names"][count:])
    if not second or not names or second.lower() == names[0].lower():
        return shaded(part, names[:1], names[1:])
    return shaded(part, [names[0], second], [n for n in names[1:] if n.lower() != second.lower()])


def row_names(glyph, names):
    """The white and gray names of a part in the list, the radical's dictionary meaning first."""
    part, names = glyph or names[0], [n for n in names if n[0] != "×"]
    meanings = [m.strip() for m in re.split("[,;]", RADICALS.get(glyph, ("", ""))[1]) if m.strip()]
    if meanings and part not in SECOND and not EDITS.get(part, {}).get("names"):
        known = {m.lower() for m in meanings}
        return shaded(part, meanings, [n for n in names if n.lower() not in known])
    unique = {}
    for name in [*meanings, *names]:
        unique.setdefault(name.lower(), name)
    return white_and_gray(part, list(unique.values()))


def names_html(white, gray, css="", dev=None):
    """Both lists of names. With dev (the part they belong to) a click moves a name to the other list."""
    def one(name, shade):
        tip = "Click to make it white or gray"
        return f'<span class="dev" data-do="name:{escape(dev)}&#9;{escape(name)}&#9;{shade}" title="{tip}">{escape(name)}</span>' if dev else escape(name)

    rest = f' <span class="n">· {", ".join(one(n, "gray") for n in gray)}</span>' if gray else ""
    add = f' <button type="button" data-do="newname:{escape(dev)}" title="Add a name to {escape(dev)}">+ name</button>' if dev else ""
    return f'<span class="{css}">{", ".join(one(n, "white") for n in white)}</span>{rest}{add}'


def set_shade(part, name, shade, action):
    edit = EDITS.get(part, {})
    shades = {n: s for n, s in edit.get("shades", {}).items() if n.lower() != name.lower()}
    save_edit(part, edit | {"shades": shades | {name: shade}}, action)
    refresh()


def move_name(part, name, shade):
    """Dev mode: a white name becomes gray and the other way round. shade is the one it has now."""
    new = "gray" if shade == "white" else "white"
    set_shade(part, name, new, f"name {name}: {shade} -> {new}")


def changed():
    """Everything with a change other than your own and favorite stories."""
    return [char for char, edit in EDITS.items() if {k: v for k, v in edit.items() if k not in PERSONAL} != BASE.get(char, {})]


def own(edit):
    """Only your stories and favorites."""
    return {k: v for k, v in edit.items() if k in PERSONAL}


def revert(char):
    """Dev mode: back to the original, but keep the story you wrote and your favorites."""
    save_edit(char, own(EDITS.get(char, {})), "revert")


def revert_all():
    chars = changed()
    question = f"Revert your changes to {len(chars)} kanji and parts?\n\n{' '.join(chars)}\n\nStories you wrote and favorites are kept."
    if chars and askUser(question, defaultno=True):
        for char in chars:  # ponytail: reloads the data each time, batch it if hundreds of edits get slow
            revert(char)


def revert_button(char):
    tip = f"Undo all changes to {escape(char)}, but keep your story and favorites"
    return f'<button type="button" class="x" data-do="revert:{escape(char)}" title="{tip}">revert</button>' if char in changed() else ""


def add_button(char):
    return f'<button type="button" data-do="part:{escape(char)}&#9;" title="Add a part to {escape(char)}">+ part</button>'


def part_html(node, config=DEFAULTS, depth=1, parent=None):
    """One part with its own parts below it. With a parent (dev mode) a click changes the part."""
    glyph, names, children = node
    times = next((n for n in names if n.startswith("×")), "")  # 林 = 木 ×2
    main_form, meaning = RADICALS.get(glyph, (glyph, ""))
    source = next((g for g in (glyph, main_form if meaning else glyph) if g in RTK and RTK[g][1]), None)
    stories = RTK[source][1] if source else []
    part = glyph or node[1][0]
    white, gray = row_names(glyph, node[1])
    own_story = EDITS.get(source, {}).get("story")
    dev = f' data-do="part:{escape(parent)}&#9;{escape(part)}" title="Change this part of {escape(parent)}"' if parent else ""
    is_kanji = main_form == glyph and bool(RTK.get(glyph, [""])[0])  # 亻 is only a form of 人
    folded = bool(children) and depth == config["levels"]
    below = "".join(part_html(c, config, depth + 1, parent and part) for c in children)
    return (
        f'<div{" class=t" if depth == 1 else ""}><div class="p">{glyph_html(part) if icon(part) and not parent else f'<span class="g{" dev" if dev else ""}" lang="ja"{dev}>{icon(part) or "?" * bool(parent)}</span>'}'
        + f'<span class="m">{times and f"<b>{times}</b> "}{names_html(white, gray, dev=parent and part)}'
        + (kanji_tag(glyph, short=True) if is_kanji and config["part_frequency"] else "")
        + "</span>"
        + (revert_button(part) + add_button(part) if parent else "")
        + (toggle("+ parts", "sub") if folded else "")
        + (toggle("story", "ps") if stories else "")
        + "</div>"
        + (f'<div class="ps" hidden>{story_html(stories[:max(2, pinned(source))], source, own_story, bool(parent))}</div>' if stories else "")
        + (f'<div class="sub"{" hidden" if folded else ""}>{below}</div>' if children else "")
        + "</div>"
    )


def names_of(char):
    """All names without repeats, the RTK keyword first. If you edited the names, exactly those."""
    edit = EDITS.get(char, {})
    if edit.get("names"):
        return list(dict.fromkeys([*edit["names"], *edit.get("shades", ())]))
    keyword = RTK.get(char, [""])[0]
    meanings = re.split("[,;]", RADICALS.get(char, ("", ""))[1])
    unique = {}
    for name in filter(None, (n.strip() for n in [keyword, *ALSO.get(char, ()), *PART_NAMES.get(char, ()), *meanings, *edit.get("shades", ())])):
        unique.setdefault(name.lower(), name)
    return list(unique.values())


def other_forms(char):
    """The radical's other shapes that RTK has a name for: 人 -> 亻, 𠆢."""
    main = RADICALS.get(char, (char,))[0]
    rows = ""
    for form, (form_main, _) in RADICALS.items():
        if form_main == main and form != char and PART_NAMES.get(form):
            names = names_html(*white_and_gray(form, names_of(form)))
            rows += f'<div class="p">{glyph_html(form)}<span class="m">{names}</span></div>'
    return f'<div class="t"><span class="n">Other forms</span><div class="sub">{rows}</div></div>' if rows else ""


def deck_html(char):
    from .words import deck_tag  # imports from this file, so not at the top

    return deck_tag(char)


def word_html(word):
    from .words import word_tag

    return word_tag(word)


def similar_html(char):
    from .words import similar  # imports from this file, so not at the top

    chips = " ".join(
        f'<button type="button" class="c" lang="ja" data-do="find:{k}">{k}</button><span class="n">{escape((names_of(k) or [""])[0])}</span>'
        for k in similar(char)
    )
    return f'<div class="t"><span class="n">Easy to mix up with</span><br>{chips}</div>' if chips else ""


def section(char, config, extra="", is_word=False, top=""):
    """One kanji, part or named shape: keyword, parts and stories. Its other forms only if it is the whole word."""
    names = names_of(char) or ["not in RTK"]
    stories, own = RTK.get(char, ["", [], []])[1], EDITS.get(char, {}).get("story")
    count = len(stories) if config["stories"] < 0 else max(config["stories"], pinned(char))  # your own story and favorites always show
    shown, more = stories[:count], stories[count:]
    parent = char if config["dev_mode"] and config["dev_view"] else None
    parts = "".join(part_html(p, config, parent=parent) for p in tree(char))
    return (
        f'<section><button type="button" class="e" data-do="edit:{escape(char)}" title="Edit story, names and parts">✎</button>'
        + (glyph_html(char, "k") if icon(char) else "")
        + names_html(*white_and_gray(char, names), "kw", dev=parent and char)
        + (kanji_tag(char) if config["kanji_frequency"] else "")
        + (deck_html(char) if config["kanji_tags"] else "")
        + top
        + (f'<div><div class="p">{toggle("+ parts", "all")}</div><div class="all" hidden>{parts}</div></div>' if parts and config["levels"] < 0 else parts)
        + (add_button(char) + revert_button(char) if parent else "")
        + (other_forms(char) if is_word and config["other_forms"] else "")
        + story_html(shown, char, own, bool(parent))
        + (
            f'<details class="more"><summary>{"More stories" if shown else "Stories"} ({len(more)})</summary>'
            f"{story_html(more, char, own, bool(parent))}</details>"
            if more
            else ""
        )
        + (similar_html(char) if config["similar"] else "")
        + extra
        + "</section>"
    )


def panel(word, is_open=True, config=DEFAULTS):
    """The panel, with how common the word is at the top or in its own box below, which opens and closes by itself."""
    word = re.sub(r"\[.*?\]", "", strip_html(word)).strip()  # Migaku: 二人[ふたり;a]
    rows = word_rows(word, config["word_list"], word_html if config["word_tags"] else lambda word: "") if config["word_frequency"] else ""
    separate = config["word_box"]
    kanji = kanji_panel(word, is_open, config, "" if separate else rows)
    box = ""
    if separate and rows:
        remember = "" if config["word_open"] is None else ' ontoggle="pycmd(&quot;rtk-box:&quot; + this.open)"'
        box = f'<details id="rtk-word"{" open" if config["word_open"] else ""} onmousedown="{KEEP_FOCUS}"{remember}><summary>Word</summary>{rows}</details>'
    style = f'--w:{config["width"]}px;--min:{config["width_min"]}px;--pct:{config["width_percent"]}vw;--f:{config["text_size"]}px'
    return f'<div id="rtk-side" class="{config["side"]}" style="{style}">{kanji}{box}</div>' if kanji or box else ""


def kanji_panel(word, is_open, config, first):
    chars = list(dict.fromkeys(KANJI.findall(word)))
    if not chars and not first:
        return ""
    count = len(changed()) if config["dev_mode"] and config["dev_view"] else 0
    undo = f'<button type="button" class="x" data-do="revertall:">Revert all changes ({count})</button>' if count else ""
    sections = undo + first + "".join(section(c, config, is_word=c == word) for c in chars)
    view = "on" if config["dev_view"] else "off"
    tip = "Switch between the dev view and the normal view"
    toggle = f' <button type="button" data-do="devview:" title="{tip}">dev: {view}</button>' if config["dev_mode"] else ""
    return (
        f'<details id="rtk"'
        f'{" open" if is_open else ""} onmousedown="{KEEP_FOCUS}" onclick="{ON_CLICK}" ontoggle="pycmd(&quot;rtk:&quot; + this.open)">'
        f"<summary>RTK{toggle}</summary>{sections}</details>"
    )


def settings():
    """Saved settings, with the default for anything missing or out of range."""
    saved = mw.addonManager.getConfig(__name__) or {}
    saved = {"word_tags": saved.get("deck_tags"), "kanji_tags": saved.get("deck_tags")} | saved  # they were one setting for a day
    config = dict(DEFAULTS)
    for key, (low, high) in LIMITS.items():
        if type(saved.get(key)) is int and low <= saved[key] <= high:
            config[key] = saved[key]
    config["side"] = "left" if saved.get("side") == "left" else "right"
    config["word_list"] = saved["word_list"] if saved.get("word_list") in tuple(WORD_LISTS) else "global"
    config["width_min"] = min(config["width_min"], config["width"])
    config["open_only_on_answer"] = saved.get("open_only_on_answer") is True
    config["dev_mode"] = saved.get("dev_mode") is True
    config["dev_view"] = mw.pm.profile.get(DEV_KEY, True)
    config["word_open"] = mw.pm.profile.get(WORD_KEY, True)
    for key in ("other_forms", "similar", "word_tags", "kanji_tags", "kanji_decks_only", "kanji_frequency", "part_frequency", "word_frequency", "word_box"):
        config[key] = saved[key] if type(saved.get(key)) is bool else DEFAULTS[key]
    marked = saved.get("kanji_decks")
    config["kanji_decks"] = [d for d in marked if isinstance(d, str)] if isinstance(marked, list) else None
    fields = saved.get("fields")
    config["fields"] = {k: v for k, v in fields.items() if isinstance(v, str)} if isinstance(fields, dict) else {}
    return config


def linked_field(deck_id, note, fields):
    """Field chosen in the settings for the deck or its nearest parent ("" = off), else the automatic one."""
    for i in [deck_id, *(d["id"] for d in reversed(mw.col.decks.parents(deck_id)))]:
        if str(i) in fields:
            return fields[str(i)]
    return next((f for f in AUTOMATIC_FIELDS + (cloze.FIELDS if cloze else ()) if f in note), "")


def waits(field, note):
    """Here the panel would give the answer away on the question side."""
    return field in ANSWER_FIELDS or bool(cloze and cloze.is_cloze(note))


def card_word(card, note, field):
    return cloze.card_text(card, note, field) if cloze else note[field]


def hide_word(config, wait, is_answer):
    """Where the panel waits for the answer, so does the word box: word_open None is closed, and a click is just a peek."""
    if not is_answer and (config["open_only_on_answer"] or wait):
        config["word_open"] = None


def on_card_will_show(text, card, kind):
    note, config = card.note(), settings()
    field = linked_field(card.odid or card.did, note, config["fields"])
    if field not in note:
        return text
    is_answer = kind.endswith("Answer")
    is_open = is_answer if config["open_only_on_answer"] else mw.pm.profile.get(OPEN_KEY, True)
    if waits(field, note) and not is_answer:
        is_open = False
    hide_word(config, waits(field, note), is_answer)
    html = panel(card_word(card, note, field), is_open, config)
    return text + STYLE + html if html else text


# Replaces the panel's content but keeps the scroll position and what you had opened.
SWAP = """(box, put) => {
  const all = () => [...box().querySelectorAll("details, .ps, .sub, .all, button[aria-expanded]")];
  const top = box().scrollTop, page = scrollY, old = all().map(e => [e.open, e.hidden, e.getAttribute("aria-expanded")]);
  put();
  const now = all();
  if (now.length === old.length) now.forEach((e, i) => {
    if (e.tagName === "DETAILS") e.open = old[i][0];
    e.hidden = old[i][1];
    if (old[i][2]) e.setAttribute("aria-expanded", old[i][2]);
  });
  box().scrollTop = top; scrollTo(0, page);
}"""


def refresh(keep_folds=True):
    """Show an edit or new settings at once: in the panel of the card under review and in the search window.

    An open panel stays open and a closed one closed, so the question side never gives the answer away.
    """
    from . import search

    card = mw.reviewer.card if mw.state == "review" else None
    if card:
        note, config = card.note(), settings()
        field = linked_field(card.odid or card.did, note, config["fields"])
        hide_word(config, waits(field, note), mw.reviewer.state == "answer")
        html = panel(card_word(card, note, field), True, config) if field in note else ""
        box, side, own = (f"document.getElementById('{i}')" for i in ("rtk", "rtk-side", "rtk-word"))
        put = (
            f"() => {{ const open = !{box} || {box}.open, word = {own}?.open; {side}.outerHTML = {json.dumps(html)};"
            f" if ({box}) {box}.open = open; if ({own} && word !== undefined) {own}.open = word; }}"
        )
        mw.web.eval(f"if ({box}) ({SWAP})(() => {box}, {put})" if keep_folds else f"if ({side}) ({put})()")
    if search.window:
        search.window.reload()


def toggle_dev_view():
    mw.pm.profile[DEV_KEY] = not settings()["dev_view"]
    refresh()


def on_js_message(handled, message, context):
    command, _, target = message.partition(":")
    if command in ("rtk-find", "rtk-edit", "rtk-part", "rtk-pick", "rtk-symbol", "rtk-word", "rtk-name", "rtk-newname", "rtk-revert", "rtk-revertall", "rtk-devview", "rtk-favorite", "rtk-cards"):
        from . import edit, search, words

        actions = {
            "rtk-find": search.show_search,
            "rtk-edit": edit.show_edit,
            "rtk-cards": lambda t: words.show_cards(*t.split("\t")),
            "rtk-part": lambda t: search.start_pick(*t.split("\t")),
            "rtk-pick": search.finish_pick,
            "rtk-symbol": search.pick_symbol,
            "rtk-name": lambda t: move_name(*t.split("\t")),
            "rtk-newname": edit.show_new_name,
            "rtk-revert": lambda t: (revert(t), refresh()),
            "rtk-revertall": lambda t: (revert_all(), refresh()),
            "rtk-favorite": lambda t: toggle_favorite(*t.split("\t", 1)),
            "rtk-devview": lambda t: toggle_dev_view(),
            "rtk-word": lambda t: next_color(*t.split("\t")),
        }
        # after this message is done: a window must not open inside the web view's own call
        QTimer.singleShot(0, lambda: actions[command](target))
        return (True, None)
    if command == "rtk-box":
        mw.pm.profile[WORD_KEY] = target == "true"
        return (True, None)
    if not message.startswith("rtk:"):
        return handled
    if not settings()["open_only_on_answer"]:  # in answer-only mode a click is just a peek
        mw.pm.profile[OPEN_KEY] = message == "rtk:true"
    return (True, None)


def deck_fields():
    """[(deck id, name, [fields of the notes in it and its subdecks])], decks without cards left out."""
    note_types = {}
    for deck_id, mid in mw.col.db.all(
        "select distinct case when c.odid then c.odid else c.did end, n.mid from cards c join notes n on n.id = c.nid"
    ):
        for i in [deck_id, *(d["id"] for d in mw.col.decks.parents(deck_id))]:
            note_types.setdefault(i, {})[mid] = None
    return [
        (d.id, d.name, list(dict.fromkeys(f["name"] for mid in note_types[d.id] for f in mw.col.models.get(mid)["flds"])))
        for d in mw.col.decks.all_names_and_ids()
        if d.id in note_types
    ]


def field_table(linked, marked):
    """(table, {deck id: combo box}, {deck id: item with a checkmark for kanji decks}); a box's data is the field, "" for off or None for automatic."""
    decks = deck_fields()
    table, boxes, marks = QTableWidget(len(decks), 3), {}, {}
    table.setHorizontalHeaderLabels(["Deck", "Field with the kanji", "Kanji/radicals"])
    table.horizontalHeaderItem(2).setToolTip("Mark decks that teach single kanji or radicals. What you have only studied there gets the tag kanji, not studied. Decks inside a marked deck count too.")
    table.verticalHeader().hide()
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    table.setColumnWidth(1, 190)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
    table.setMinimumSize(560, 260)
    for row, (deck_id, name, fields) in enumerate(decks):
        item = QTableWidgetItem("    " * name.count("::") + name.split("::")[-1])
        item.setToolTip(name)
        table.setItem(row, 0, item)
        box = QComboBox()
        box.wheelEvent = lambda event: event.ignore()  # scroll the list, don't change the field
        box.addItem("Automatic", None)
        box.addItem("Off", "")
        chosen = linked.get(str(deck_id))
        for field in fields + ([chosen] if chosen and chosen not in fields else []):
            box.addItem(field, field)
        box.setCurrentIndex(0 if chosen is None else box.findData(chosen))
        table.setCellWidget(row, 1, box)
        boxes[str(deck_id)] = box
        mark = QTableWidgetItem()
        mark.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
        mark.setCheckState(Qt.CheckState.Checked if str(deck_id) in marked else Qt.CheckState.Unchecked)
        mark.setToolTip(f"{name} is a kanji or radical deck")
        table.setItem(row, 2, mark)
        marks[str(deck_id)] = mark
    return table, boxes, marks


def show_settings():
    config = settings()
    dialog = QDialog(mw)
    dialog.setWindowTitle("RTK Overlay settings")
    grid = QGridLayout(dialog)

    def group(title, *place):
        box = QGroupBox(title)
        grid.addWidget(box, *place)
        return QFormLayout(box)

    look, content = group("Panel", 0, 0), group("Kanji", 1, 0)
    frequency, decks, dev = group("Frequency", 0, 1), group("Decks", 1, 1, 2, 1), group("Dev mode", 2, 0)

    def number(form, label, key, suffix="", step=1):
        box = QSpinBox()
        box.setObjectName(key)
        box.setRange(*LIMITS[key])
        box.setSingleStep(step)
        box.setSuffix(suffix)
        box.setValue(config[key])
        form.addRow(label, box)
        return box

    def number_list(form, label, key, none, everything, tip):
        """0, 1, 2 … All; none and everything are the values saved for 0 and All."""
        box = QComboBox()
        box.setObjectName(key)
        for text, value in [("0", none), *((str(n), n) for n in range(1, LIMITS[key][1] + 1)), ("All", everything)]:
            box.addItem(text, value)
        box.setCurrentIndex(box.findData(config[key]))
        box.setToolTip(tip)
        form.addRow(label, box)
        return box

    def check(form, label, key, tip="", indent=0):
        box = QCheckBox(label)
        box.setObjectName(key)
        box.setToolTip(tip)
        box.setChecked(config[key])
        row = QHBoxLayout()
        row.addSpacing(indent)
        row.addWidget(box)
        form.addRow(row)
        return box

    numbers = {
        "width_percent": number(look, "Width:", "width_percent", " % of the window"),
        "width_min": number(look, "But at least:", "width_min", " px", 20),
        "width": number(look, "And at most:", "width", " px", 20),
        "text_size": number(look, "Text size:", "text_size", " px"),
    }
    lists = {
        "stories": number_list(content, "Stories shown:", "stories", 0, -1, "The rest are under More stories. Your own story and favorites always show."),
        "levels": number_list(
            content, "Levels of parts:", "levels", -1, 0, "0 shows only the kanji, 1 also its direct parts. The + parts button opens the rest."
        ),
    }
    side = QComboBox()
    side.addItems(["Right", "Left"])
    side.setCurrentText(config["side"].title())
    look.addRow("Side:", side)
    checks = {
        "open_only_on_answer": check(
            look, "Open on the answer, close for the next word", "open_only_on_answer", "When off, the panel stays open or closed the way you last left it."
        ),
        "other_forms": check(content, "Show other forms when the kanji is the whole word (人: 亻 𠆢)", "other_forms"),
        "similar": check(content, "Show kanji from my words that are easy to mix up", "similar"),
        "kanji_frequency": check(frequency, "Show how common each kanji is", "kanji_frequency"),
        "part_frequency": check(frequency, "Show how common a part is, if it is also a kanji (力 in 勝: #50)", "part_frequency", "Parts that are only a form of a kanji, like 亻, get no number."),
        "word_frequency": check(frequency, "Show how common the word is", "word_frequency", "At the top of the panel, for each reading."),
        "word_box": check(frequency, "Show the word in a separate box under the panel", "word_box"),
        "word_tags": check(
            decks, 'Show "studied" on words I have studied', "word_tags", "Looks for the word in all your decks that aren't marked as kanji/radicals."
        ),
        "kanji_tags": check(decks, 'Show "studied" on kanji I have studied', "kanji_tags", "Looks for the kanji in all your decks, also inside words."),
        "kanji_decks_only": check(
            decks,
            "Only if I studied the kanji itself in a kanji/radical deck",
            "kanji_decks_only",
            "Looks only in the decks marked as kanji/radicals below. Example: you have studied 成功, but not 成 itself. Then 成 gets no tag.",
            indent=24,
        ),
        "dev_mode": check(dev, "Click a part to change it, and log every change", "dev_mode", f"The log is {LOG_FILE}"),
    }
    word_list = QComboBox()
    for key in WORD_LISTS:
        word_list.addItem(key.title(), key)
    word_list.setCurrentIndex(word_list.findData(config["word_list"]))
    word_list.setToolTip("Global counts all kinds of media, Anime only anime. The kanji always use their own list.")
    word_list.setEnabled(config["word_frequency"])
    checks["word_frequency"].toggled.connect(word_list.setEnabled)
    frequency.addRow("Word list:", word_list)
    source = QLabel(f'The numbers come from the Global, Anime and Kanji lists on <a href="{SOURCE}">jiten.moe</a>.', wordWrap=True)
    source.setOpenExternalLinks(True)
    source.setToolTip(SOURCE)
    frequency.addRow(source)
    checks["kanji_decks_only"].setEnabled(config["kanji_tags"])
    checks["kanji_tags"].toggled.connect(checks["kanji_decks_only"].setEnabled)
    checks["word_box"].setEnabled(config["word_frequency"])
    checks["word_frequency"].toggled.connect(checks["word_box"].setEnabled)
    from .words import marked_decks, read_decks

    table, field_boxes, marks = field_table(config["fields"], marked_decks())
    decks.addRow(table)
    decks.addRow(QLabel("Automatic: same as the deck above it, otherwise the field Word, or Kanji if there is no Word.", wordWrap=True))
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    grid.addWidget(buttons, 3, 0, 1, 2)
    if dialog.exec():
        new = {key: box.value() for key, box in numbers.items()} | {key: box.currentData() for key, box in lists.items()}
        new |= {"side": side.currentText().lower(), "word_list": word_list.currentData()} | {key: box.isChecked() for key, box in checks.items()}
        chosen = {deck: box.currentData() for deck, box in field_boxes.items()}
        new["fields"] = {k: v for k, v in (config["fields"] | chosen).items() if v is not None}
        new["kanji_decks"] = [deck for deck, mark in marks.items() if mark.checkState() == Qt.CheckState.Checked]
        mw.addonManager.writeConfig(__name__, new)
        read_decks.cache_clear()  # the fields may have changed
        refresh(keep_folds=False)  # the old folds would hide a new number of levels


def add_menu():
    from .search import show_search  # imports from this file, so not at the top

    search = QAction("RTK search…", mw)
    search.setShortcut("Ctrl+Shift+K")
    search.triggered.connect(lambda: show_search())
    mw.form.menuTools.addAction(search)
    action = QAction("RTK Overlay settings…", mw)
    action.triggered.connect(lambda: show_settings())
    mw.form.menuTools.addAction(action)
    mw.addonManager.setConfigAction(__name__, show_settings)


read_edits()
load_data()
gui_hooks.main_window_did_init.append(add_menu)
gui_hooks.card_will_show.append(on_card_will_show)
gui_hooks.webview_did_receive_js_message.append(on_js_message)
