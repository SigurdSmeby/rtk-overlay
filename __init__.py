"""Show RTK keyword, parts and stories for the word's kanji beside each card.

All kanji data is in the add-on; only your own words are read from your decks.
stories.json: {kanji: [keyword, [stories], [[direct part, [RTK names]], ...]]}
A shape without a character has part "" and its own entry under its first RTK name.
radicals.json: forms {any form of a radical: [main form, meaning]}, e.g. 氵 -> [水, water];
radical {kanji: its main radical}; also {kanji: [keywords from other RTK editions]}.
Sources: structure from github.com/gabor-kovacs/the-kanji-map (built on KanjiVG, CC BY-SA 3.0), checked by
stroke count and completed by hand; names and stories from github.com/hochanh/rtk-search.
"""
import json
import os
import re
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
    QHeaderView,
    QLabel,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QTimer,
)

AUTOMATIC_FIELDS = ("Word", "Kanji")  # the first one a note has
ANSWER_FIELDS = ("Kanji", "Radical")  # here the panel is the answer itself
LOOKALIKE = {"肉": "月", "匸": "匚"}  # radical -> how it is drawn inside a kanji
OPEN_KEY = "rtk_overlay_open"  # kept in the Anki profile, so it survives restarts
RTK = {}  # filled by load_data()
_info = json.loads((Path(__file__).parent / "radicals.json").read_text(encoding="utf8"))
RADICALS, MAIN_RADICAL, ALSO = _info["forms"], _info["radical"], _info["also"]

USER_FILES = Path(__file__).parent / "user_files"  # Anki keeps this folder when an add-on updates
FIXES = USER_FILES / "fixes.txt"
EDITS_FILE = USER_FILES / "my_edits.json"
EDITS = {}  # made with the pencil button: {kanji: {"story": text, "names": [names], "parts": "亠 𠃊"}}, only what changed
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
        entry = RTK.setdefault(char, ["", [], []])
        if "parts" in edit:
            set_parts(char, edit["parts"])
        if edit.get("story"):
            entry[1].insert(0, edit["story"])
    PART_NAMES.clear()
    for _, _, parts in RTK.values():
        for glyph, names in parts:
            PART_NAMES.setdefault(glyph or names[0], {}).update(dict.fromkeys(n for n in names if n[0] != "×"))


def read_edits():
    """Your edits from disk. A damaged file is set aside, so the next save can't overwrite it."""
    if not EDITS_FILE.exists():
        return
    try:
        saved = json.loads(EDITS_FILE.read_text(encoding="utf8"))
        EDITS.update({char: edit for char, edit in saved.items() if isinstance(edit, dict)})
    except (ValueError, AttributeError):
        os.replace(EDITS_FILE, EDITS_FILE.with_suffix(".broken.json"))


def save_edit(char, edit):
    """Store the edit for one kanji ({} = back to the original) and use it right away."""
    changed = {k: v for k, v in EDITS.items() if k != char} | ({char: edit} if edit else {})
    USER_FILES.mkdir(exist_ok=True)
    temporary = EDITS_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(changed, ensure_ascii=False, indent=1), encoding="utf8")
    os.replace(temporary, EDITS_FILE)
    EDITS.clear()
    EDITS.update(changed)
    load_data()


read_edits()
load_data()

KANJI = re.compile(r"[㐀-䶿一-鿿豈-﫿]")

DEFAULTS = {"width": 460, "text_size": 15, "side": "right", "stories": 2, "levels": 0, "open_only_on_answer": False, "other_forms": True, "similar": True, "fields": {}}
LIMITS = {"width": (200, 2000), "text_size": (10, 30), "stories": (0, 4), "levels": (0, 6)}  # levels 0 = all

STYLE = """<style>
#rtk{position:fixed;top:12px;right:12px;z-index:9999;box-sizing:border-box;width:min(var(--w),calc(100vw - 24px));
max-height:calc(100vh - 24px);overflow:auto;padding:4px 16px;border-radius:10px;text-align:left;
font-size:var(--f);line-height:1.45;background:#fff;color:#222;border:1px solid #ccc;box-shadow:0 4px 18px #0004}
#rtk.left{right:auto;left:12px}
#rtk summary{cursor:pointer;font-size:calc(var(--f)*.87);opacity:.6}
#rtk:not([open]){width:auto}
#rtk section+section{border-top:1px solid #8886}
#rtk section{padding:10px 0}
#rtk .k{font-size:calc(var(--f)*2.27);line-height:1.2;margin-right:10px}
#rtk .kw{font-size:calc(var(--f)*1.27);font-weight:700}
#rtk .p{display:flex;gap:8px;align-items:baseline}
#rtk .m{flex:1}
#rtk .sub{margin-left:11px;padding-left:14px;border-left:2px solid #8885;font-size:calc(var(--f)*.9)}
#rtk .sub .g{font-size:calc(var(--f)*1.07);min-width:20px}
#rtk .t{margin-top:6px}
#rtk .g{font-size:calc(var(--f)*1.33);min-width:24px;text-align:center}
#rtk .n{opacity:.65}
#rtk .r{white-space:nowrap;font-size:calc(var(--f)*.73);padding:0 6px;border:1px solid #8888;border-radius:8px}
#rtk button{all:unset;cursor:pointer;white-space:nowrap;font-size:calc(var(--f)*.8);padding:0 6px;border-radius:4px;opacity:.6}
#rtk button:hover,#rtk button:focus-visible,#rtk button[aria-expanded=true]{background:#8883;opacity:1}
#rtk button.g,#rtk button.k{padding:0;opacity:1}
#rtk .c{opacity:1;font-size:calc(var(--f)*1.33);padding:1px 4px}
#rtk .e{float:right;font-size:calc(var(--f)*1.07)}
#rtk .s.own{border-color:#3fa46a;white-space:pre-line}
#rtk .s{margin-top:10px;padding:8px 12px;border-left:3px solid #5586cd;border-radius:4px;background:#8882}
#rtk .ps .s{margin:4px 0 6px;font-size:calc(var(--f)*.9)}
#rtk .more{margin-top:8px}
#rtk [hidden]{display:none}
.nightMode #rtk{background:#2c2c2c;color:#eee;border-color:#555}
</style>"""

# Clicking must not move keyboard focus into the panel, or Space would press the button instead of showing the answer.
KEEP_FOCUS = "if (event.target.closest('button,summary')) event.preventDefault()"
ON_CLICK = (
    "const hit = event.target.closest('[data-q],[data-edit]');"
    "if (hit) pycmd(hit.dataset.q ? 'rtk-find:' + hit.dataset.q : 'rtk-edit:' + hit.dataset.edit)"
)


def tree(char, above=()):
    """[(glyph, names, children)] for a kanji, or for the name of a shape without a character."""
    above = (*above, char)
    return [
        (glyph, names, tree(glyph or names[0], above))
        for glyph, names in RTK.get(char, ["", [], []])[2]
        if (glyph or names[0]) not in above
    ]


def find_parts(char):
    """(tree of parts, the node that is the kanji's main radical)"""
    top = tree(char)
    main = lambda g: RADICALS.get(g, (g,))[0]
    radical = main(MAIN_RADICAL.get(char, ""))
    if not radical or radical == main(char):
        return top, None
    level = top
    while level:  # outermost match wins
        for node in level:
            if main(node[0]) in (radical, LOOKALIKE.get(radical)):
                return top, node
        level = [child for node in level for child in node[2]]
    return top, (radical, [], [])  # not visible in the modern form, e.g. 来 is filed under 人 (from 來)


def story_html(stories, own=None):
    return "".join(f'<div class="s{" own" if s == own else ""}">{escape(s)}</div>' for s in stories)


def glyph_html(glyph, kind="g"):
    """A part (g) or the main kanji (k) that you can click to look it up."""
    return f'<button type="button" class="{kind}" lang="ja" data-q="{escape(glyph)}" title="Look up">{escape(glyph)}</button>'


def toggle(label, target):
    """Button that shows or hides the part's own .target block."""
    js = (
        f"const e = this.parentNode.parentNode.querySelector(':scope > .{target}');"
        "e.hidden = !e.hidden; this.setAttribute('aria-expanded', !e.hidden)"
    )
    return f'<button type="button" aria-expanded="false" onclick="{js}">{label}</button>'


def part_html(node, main_radical, levels=0, depth=1):
    glyph, names, children = node
    times = next((n for n in names if n.startswith("×")), "")  # 林 = 木 ×2
    names = [n for n in names if n != times]
    main_form, meaning = RADICALS.get(glyph, (glyph, ""))
    known = {m.strip().lower() for m in meaning.split(",")}
    names = [n for n in names if n.lower() not in known]
    stories = next((RTK[g][1] for g in (glyph, main_form if meaning else glyph) if g in RTK and RTK[g][1]), [])
    part = glyph or node[1][0]
    if EDITS.get(part, {}).get("names"):
        meaning, *names = EDITS[part]["names"]
    elif not meaning and names:
        meaning, names = names[0], names[1:]
    own_story = next((EDITS[g].get("story") for g in (part, main_form) if g in EDITS), None)
    folded = bool(children) and depth == levels
    below = "".join(part_html(c, main_radical, levels, depth + 1) for c in children)
    return (
        f'<div{" class=t" if depth == 1 else ""}><div class="p">{glyph_html(glyph) if glyph else '<span class="g"></span>'}'
        + f'<span class="m">{times and f"<b>{times}</b> "}{escape(meaning)}'
        + (f' <span class="n">· {escape(", ".join(names))}</span>' if names else "")
        + (' <span class="r">main radical</span>' if node is main_radical else "")
        + "</span>"
        + (toggle("+ parts", "sub") if folded else "")
        + (toggle("story", "ps") if stories else "")
        + "</div>"
        + (f'<div class="ps" hidden>{story_html(stories[:2], own_story)}</div>' if stories else "")
        + (f'<div class="sub"{" hidden" if folded else ""}>{below}</div>' if children else "")
        + "</div>"
    )


def filed_under(parts, node):
    """Line for a main radical that isn't one of the parts shown."""
    def shown(level):
        return any(n is node or shown(n[2]) for n in level)

    if not node or shown(parts):
        return ""
    meaning = RADICALS.get(node[0], ("", ""))[1]
    return f'<div class="t n" lang="ja">Dictionary radical: {escape(node[0])} {escape(meaning)}</div>'


def names_of(char):
    """All names without repeats, the RTK keyword first. If you edited the names, exactly those."""
    if EDITS.get(char, {}).get("names"):
        return list(EDITS[char]["names"])
    keyword = RTK.get(char, [""])[0]
    meanings = re.split("[,;]", RADICALS.get(char, ("", ""))[1])
    unique = {}
    for name in filter(None, (n.strip() for n in [keyword, *ALSO.get(char, ()), *PART_NAMES.get(char, ()), *meanings])):
        unique.setdefault(name.lower(), name)
    return list(unique.values())


def other_forms(char):
    """The radical's other shapes that RTK has a name for: 人 -> 亻, 𠆢."""
    main = RADICALS.get(char, (char,))[0]
    rows = ""
    for form, (form_main, _) in RADICALS.items():
        if form_main == main and form != char and PART_NAMES.get(form):
            first, *rest = names_of(form)
            rows += (
                f'<div class="p">{glyph_html(form)}<span class="m">{escape(first)}'
                + (f' <span class="n">· {escape(", ".join(rest))}</span>' if rest else "")
                + "</span></div>"
            )
    return f'<div class="t"><span class="n">Other forms</span><div class="sub">{rows}</div></div>' if rows else ""


def similar_html(char):
    from .words import similar  # imports from this file, so not at the top

    chips = " ".join(
        f'<button type="button" class="c" lang="ja" data-q="{k}">{k}</button><span class="n">{escape((names_of(k) or [""])[0])}</span>'
        for k in similar(char)
    )
    return f'<div class="t"><span class="n">Easy to mix up with</span><br>{chips}</div>' if chips else ""


def section(char, config, extra="", is_word=False):
    """One kanji, part or named shape: keyword, parts and stories. Its other forms only if it is the whole word."""
    names = names_of(char) or ["not in RTK"]
    stories, own = RTK.get(char, ["", [], []])[1], EDITS.get(char, {}).get("story")
    count = max(config["stories"], 1 if own else 0)  # your own story always shows
    shown, more = stories[:count], stories[count:]
    parts, main_radical = find_parts(char)
    return (
        f'<section><button type="button" class="e" data-edit="{escape(char)}" title="Edit story, names and parts">✎</button>'
        + (glyph_html(char, "k") if len(char) == 1 else "")
        + f'<span class="kw">{escape(names[0])}</span>'
        + (f' <span class="n">· {escape(", ".join(names[1:]))}</span>' if names[1:] else "")
        + "".join(part_html(p, main_radical, config["levels"]) for p in parts)
        + filed_under(parts, main_radical)
        + (other_forms(char) if is_word and config["other_forms"] else "")
        + story_html(shown, own)
        + (
            f'<details class="more"><summary>{"More stories" if shown else "Stories"} ({len(more)})</summary>'
            f"{story_html(more, own)}</details>"
            if more
            else ""
        )
        + (similar_html(char) if config["similar"] else "")
        + extra
        + "</section>"
    )


def panel(word, is_open=True, config=DEFAULTS):
    word = re.sub(r"\[.*?\]", "", strip_html(word)).strip()  # Migaku: 二人[ふたり;a]
    chars = list(dict.fromkeys(KANJI.findall(word)))
    if not chars:
        return ""
    sections = "".join(section(c, config, is_word=c == word) for c in chars)
    return (
        f'<details id="rtk" class="{config["side"]}" style="--w:{config["width"]}px;--f:{config["text_size"]}px"'
        f'{" open" if is_open else ""} onmousedown="{KEEP_FOCUS}" onclick="{ON_CLICK}" ontoggle="pycmd(&quot;rtk:&quot; + this.open)">'
        f"<summary>RTK</summary>{sections}</details>"
    )


def settings():
    """Saved settings, with the default for anything missing or out of range."""
    saved = mw.addonManager.getConfig(__name__) or {}
    config = dict(DEFAULTS)
    for key, (low, high) in LIMITS.items():
        if type(saved.get(key)) is int and low <= saved[key] <= high:
            config[key] = saved[key]
    config["side"] = "left" if saved.get("side") == "left" else "right"
    config["open_only_on_answer"] = saved.get("open_only_on_answer") is True
    for key in ("other_forms", "similar"):
        config[key] = saved.get(key) is not False
    fields = saved.get("fields")
    config["fields"] = {k: v for k, v in fields.items() if isinstance(v, str)} if isinstance(fields, dict) else {}
    return config


def linked_field(deck_id, note, fields):
    """Field chosen in the settings for the deck or its nearest parent ("" = off), else the automatic one."""
    for i in [deck_id, *(d["id"] for d in reversed(mw.col.decks.parents(deck_id)))]:
        if str(i) in fields:
            return fields[str(i)]
    return next((f for f in AUTOMATIC_FIELDS if f in note), "")


def on_card_will_show(text, card, kind):
    note, config = card.note(), settings()
    field = linked_field(card.odid or card.did, note, config["fields"])
    if field not in note:
        return text
    is_answer = kind.endswith("Answer")
    is_open = is_answer if config["open_only_on_answer"] else mw.pm.profile.get(OPEN_KEY, True)
    if field in ANSWER_FIELDS and not is_answer:
        is_open = False
    html = panel(note[field], is_open, config)
    return text + STYLE + html if html else text


def refresh():
    """Show an edit at once: in the panel of the card under review and in the search window."""
    from . import search

    card = mw.reviewer.card if mw.state == "review" else None
    if card:
        note, config = card.note(), settings()
        field = linked_field(card.odid or card.did, note, config["fields"])
        html = panel(note[field], True, config) if field in note else ""
        mw.web.eval(f"{{const e = document.getElementById('rtk'); if (e) e.outerHTML = {json.dumps(html)};}}")
    if search.window:
        search.window.reload()


def on_js_message(handled, message, context):
    command, _, char = message.partition(":")
    if command in ("rtk-find", "rtk-edit"):
        from .edit import show_edit
        from .search import show_search

        # after this message is done: a window must not open inside the web view's own call
        QTimer.singleShot(0, lambda: show_search(char) if command == "rtk-find" else show_edit(char))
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


def field_table(linked):
    """(table, {deck id: combo box}); a box's data is the field, "" for off or None for automatic."""
    decks = deck_fields()
    table, boxes = QTableWidget(len(decks), 2), {}
    table.setHorizontalHeaderLabels(["Deck", "Field with the kanji"])
    table.verticalHeader().hide()
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    table.setColumnWidth(1, 190)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
    table.setMinimumSize(520, 260)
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
    return table, boxes


def show_settings():
    config = settings()
    dialog = QDialog(mw)
    dialog.setWindowTitle("RTK Overlay settings")
    form = QFormLayout(dialog)

    def number(label, key, suffix="", step=1):
        box = QSpinBox()
        box.setObjectName(key)
        box.setRange(*LIMITS[key])
        box.setSingleStep(step)
        box.setSuffix(suffix)
        box.setValue(config[key])
        form.addRow(label, box)
        return box

    numbers = {
        "width": number("Panel width:", "width", " px", 20),
        "text_size": number("Text size:", "text_size", " px"),
        "stories": number("Stories shown:", "stories"),
        "levels": number("Levels of parts:", "levels"),
    }
    numbers["levels"].setSpecialValueText("All")
    numbers["levels"].setToolTip("1 shows only the direct parts. Deeper parts open with the + parts button.")
    side = QComboBox()
    side.addItems(["Right", "Left"])
    side.setCurrentText(config["side"].title())
    form.addRow("Side:", side)
    answer_box = QCheckBox("Open on the answer, close for the next word")
    answer_box.setToolTip("When off, the panel stays open or closed the way you last left it.")
    answer_box.setChecked(config["open_only_on_answer"])
    form.addRow(answer_box)
    forms_box = QCheckBox("Show other forms when the kanji is the whole word (人: 亻 𠆢)")
    forms_box.setChecked(config["other_forms"])
    form.addRow(forms_box)
    similar_box = QCheckBox("Show kanji from my words that are easy to mix up")
    similar_box.setChecked(config["similar"])
    form.addRow(similar_box)
    table, field_boxes = field_table(config["fields"])
    form.addRow(table)
    form.addRow(QLabel("Automatic: same as the deck above it, otherwise the field Word, or Kanji if there is no Word."))
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    form.addRow(buttons)
    if dialog.exec():
        new = {key: box.value() for key, box in numbers.items()}
        new |= {"side": side.currentText().lower(), "open_only_on_answer": answer_box.isChecked()}
        new |= {"other_forms": forms_box.isChecked(), "similar": similar_box.isChecked()}
        chosen = {deck: box.currentData() for deck, box in field_boxes.items()}
        new["fields"] = {k: v for k, v in (config["fields"] | chosen).items() if v is not None}
        mw.addonManager.writeConfig(__name__, new)
        from .words import my_words

        my_words.cache_clear()  # the fields may have changed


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


gui_hooks.main_window_did_init.append(add_menu)
gui_hooks.card_will_show.append(on_card_will_show)
gui_hooks.webview_did_receive_js_message.append(on_js_message)
