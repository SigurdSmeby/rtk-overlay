"""Search window: look up a word, kanji, part or RTK name and see where it appears."""
import json
import re
import unicodedata
from collections import defaultdict
from html import escape

from anki.utils import strip_html
from aqt import gui_hooks, mw
from aqt.qt import QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, Qt, QTimer, QVBoxLayout
from aqt.utils import tooltip
from aqt.webview import AnkiWebView

from . import (
    EDITS,
    KANJI,
    ON_CLICK,
    SWAP,
    PART_NAMES,
    RADICALS,
    RTK,
    STYLE,
    icon,
    names_of,
    parts_text,
    refresh,
    save_edit,
    section,
    settings,
    tree,
)
from .frequency import WORD_STEPS, bare, kanji_ranks, matches, ranks_of, tag
from .words import all_studied, kanji_links, my_words, read_decks, word_links, word_tag

KANA = re.compile(r"[ぁ-ヿ]")
MAX_SECTIONS, MAX_WORDS, MAX_MATCHES = 6, 100, 5

PAGE = """<style>
body{margin:0}
#rtk.search{position:static;width:auto;max-height:none;border:0;border-radius:0;box-shadow:none;min-height:100vh}
#rtk .a{margin-top:10px}
#rtk .u{display:inline-block;margin:4px 0;padding:2px 10px;opacity:1;background:#7b3fb5;color:#fff}
#rtk .u:hover{background:#9350d3}
#rtk .o{opacity:.45}
#rtk button.deck{padding:0 2px;font-size:calc(var(--f)*.8);opacity:.65;text-decoration:underline}
#rtk button.deck:hover,#rtk button.deck:focus-visible{opacity:1}
#rtk .w{display:flex;gap:10px;align-items:baseline}
#rtk .w .c{font-size:calc(var(--f)*1.13)}
</style><div id="rtk" class="search" onclick="ON_CLICK"></div><script>
const box = document.getElementById("rtk");
const swap = SWAP_JS;
function show(html, size, keep) {
  if (keep) return swap(() => box, () => { box.innerHTML = html; });
  box.style.setProperty("--f", size + "px"); box.innerHTML = html; scrollTo(0, 0); }
</script>""".replace("ON_CLICK", ON_CLICK).replace("SWAP_JS", SWAP)

TAGS = {
    "kanji": "all kanji, the most common first",
    "radical": "all radicals and their other forms",
    "part": "everything that is a part of a kanji",
    "word": "all your words",
    "studied": "what you have studied",
    "new": "what is in your decks, but not studied yet",
}
TAG = re.compile(r"[@＠](\w*)")
TAG_HELP = (
    '<section><div class="n">Search with tags:</div>'
    + "".join(f'<div class="w"><button type="button" class="deck" data-do="find:@{t}">@{t}</button><span class="n">{text}</span></div>' for t, text in TAGS.items())
    + '<div class="n">Use several together, or with text: @kanji @studied, @new water, @studied 寺</div></section>'
)
HELP = (
    '<section class="n">Type a word (解く, とく), a kanji or part (解, 氵), or a name in English '
    "(water, Socrates). Click anything in the results to look that up.</section>" + TAG_HELP
)


def plain(name):
    """Mr. T -> mr t, so punctuation and capitals don't matter."""
    return re.sub(r"[^\w ]", "", name.lower()).strip()


class Index:
    """Everything that can be searched. Built when the window opens, so it has your newest cards."""

    def __init__(self):
        self.used_in = defaultdict(set)  # part, or name of a shape without a character -> kanji, at any depth

        def walk(kanji, level):
            for glyph, part_names, children in level:
                self.used_in[glyph or part_names[0]].add(kanji)
                walk(kanji, children)

        for char, (keyword, _, _) in RTK.items():
            if keyword:  # skip shapes that only exist as parts
                walk(char, tree(char))
        self.names = {p: names_of(p) for p in {**RTK, **PART_NAMES, **RADICALS}}

        read_decks.cache_clear()  # with your newest cards
        self.words = my_words()
        self.rate()
        self.word_count = defaultdict(int)
        for word in self.words:
            for char in set(word):
                self.word_count[char] += 1

    def holders(self, part):
        """Everything that has this part in it, shapes that only exist as parts included."""
        def has(level):
            return any((glyph or names[0]) == part or has(children) for glyph, names, children in level)

        return {char for char in RTK if has(tree(char))}

    def find(self, query):
        """(parts and kanji to show, other matches, words)"""
        if len(query) > 1 or query not in self.names:
            query = unicodedata.normalize("NFKC", query)
        if KANJI.search(query) or KANA.search(query) or query in self.names and len(query) == 1:
            chars = [c for c in query if KANJI.match(c) or c in self.names and (len(query) == 1 or not KANA.match(c))]
            words = [w for w, (reading, _, _) in self.words.items() if query in w or query in reading]
            words.sort(key=lambda w: (query not in (w, self.words[w][0]), query not in w, len(w)))
            chars += [part for part, edit in EDITS.items() if edit.get("symbol") == query]
            return list(dict.fromkeys(chars)), [], words
        query = plain(query)
        if not query:
            return [], [], []
        starts, whole = re.compile(rf"\b{re.escape(query)}"), re.compile(rf"\b{re.escape(query)}\b")
        exact, near = [], []
        for part, names in self.names.items():
            names = [plain(n) for n in names]
            if query in names:
                exact.append(part)
            elif any(map(starts.search, names)):
                near.append(part)
        for found in (exact, near):
            found.sort(key=lambda p: (-len(self.used_in.get(p, ())), -self.word_count.get(p, 0)))
        words = [w for w, (_, romaji, meaning) in self.words.items() if query == plain(romaji) or whole.search(plain(meaning))]
        words.sort(key=lambda w: query not in map(plain, re.split("[,;]", self.words[w][2])))
        found = exact + near
        count = min(len(exact) or len(near), MAX_SECTIONS)
        return found[:count], found[count:], words

    def chips(self, parts):
        """Clickable kanji; the ones in none of your words are dimmed."""
        return "".join(
            f'<button type="button" class="c{"" if self.word_count.get(p) else " o"}" lang="ja" data-do="find:{escape(p)}" title="{escape(", ".join(self.names.get(p, [])))}"'
            f">{icon(p) or escape(p)}</button>"
            for p in parts
        )

    def rate(self):
        """Look up all your words in the frequency list. One with a reading gets the rank of that reading."""
        self.tags, self.rated = {}, set()  # {your word: its tag}, {(word, reading) in the list}
        config = settings()
        if not config["word_frequency"]:
            return
        ranks = ranks_of(frozenset(x for w in self.words for x in (w, *bare(w))), config["word_list"])
        for own, (reading, _, _) in self.words.items():
            found = {(w, r): rank for w in ([own] if own in ranks else bare(own)) for r, rank in ranks.get(w, {}).items()}
            mine = {reading, *bare(reading)}
            found = {key: rank for key, rank in found.items() if key[1] in mine} or found
            if found:
                self.tags[own] = tag(min(found.values()), WORD_STEPS)
                self.rated |= found.keys()

    def exact(self, query, config):
        """Rows for the words in the frequency list that aren't yours."""
        query = unicodedata.normalize("NFKC", query)
        if not config["word_frequency"] or not (KANJI.search(query) or KANA.search(query)):
            return ""
        rows = "".join(
            f'<div class="w"><button type="button" class="c" lang="ja" data-do="find:{escape(word)}">{escape(word)}</button>'
            f'<span><span class="n">{escape(reading)}</span> {tag(rank, WORD_STEPS)}</span></div>'
            for (word, reading), rank in [m for m in matches(query, config["word_list"]) if m[0] not in self.rated][:MAX_MATCHES]
        )
        return rows and f'<div class="n">Exact matches in the {config["word_list"].title()} word list</div>{rows}'

    def word_list(self, words):
        studied = word_tag if settings()["word_tags"] else lambda word: ""
        rows = "".join(
            f'<div class="w"><button type="button" class="c" lang="ja" data-do="find:{escape(w)}">{escape(w)}</button><span>'
            f'<span class="n">{escape(self.words[w][0])}</span> {escape(self.words[w][2])} {self.tags.get(w, "")}{studied(w)}{word_links(w)}</span></div>'
            for w in words[:MAX_WORDS]
        )
        return rows + (f'<div class="n">and {len(words) - MAX_WORDS} more</div>' if len(words) > MAX_WORDS else "")

    def appears_in(self, part, is_open):
        def block(title, found, html, is_open):
            return (
                f'<details class="a"{" open" if is_open else ""}><summary>{escape(title)} ({len(found)})</summary>{html}</details>'
                if found
                else ""
            )

        main = lambda p: RADICALS.get(p, (p,))[0]
        others = [p for p in self.used_in if p != part and main(p) == main(part)] if part in RADICALS else []
        out = ""
        for form in [part, *others]:
            kanji = sorted(self.used_in.get(form, set()) - {part}, key=lambda k: (-self.word_count.get(k, 0), k))
            title = f"Kanji with {form}" if form == part else f"Kanji with the form {form}"
            out += block(title, kanji, self.chips(kanji), is_open and form == part)
        words = sorted((w for w in self.words if part in w), key=len) if len(part) == 1 else []
        return out + block(f"Your words with {part}", words, self.word_list(words), is_open)

    def tagged(self, query):
        """Everything with the @tags in the query, and that fits the rest of its text."""
        typed = [t.lower() for t in TAG.findall(unicodedata.normalize("NFKC", query))]
        tags = {next((t for t in TAGS if typed_tag and (t + "s").startswith(typed_tag)), None) for typed_tag in typed}  # @rad and @radicals too
        if None in tags:
            return TAG_HELP
        text = TAG.sub(" ", query).strip()
        often_used = lambda p: (-len(self.used_in.get(p, ())), p)
        ranks = kanji_ranks()
        groups = {
            "kanji": sorted((k for k, row in RTK.items() if row[0] and KANJI.fullmatch(k)), key=lambda k: (ranks.get(k, len(ranks) + 1), k)),
            "radical": sorted(RADICALS, key=often_used),
            "part": sorted(self.used_in, key=often_used),
            "word": sorted(self.words, key=lambda w: (len(w), w)),
        }
        # without a kind: all of them, but the radicals are parts too
        groups = {kind: found for kind, found in groups.items() if kind in tags or not tags & groups.keys() and kind != "part"}
        if tags & {"studied", "new"}:
            chars, words = all_studied()
            wanted = {tag == "studied" for tag in tags & {"studied", "new"}}
            groups = {kind: [x for x in found if (words if kind == "word" else chars).get(x) in wanted] for kind, found in groups.items()}
        if text:
            parts, others, words = self.find(text)
            fits = {*parts, *others, *self.used_in.get(text, ())}  # @kanji 寺: also the kanji with 寺 in them
            groups = {kind: [x for x in found if x in (set(words) if kind == "word" else fits)] for kind, found in groups.items()}
        titles = {"kanji": "Kanji", "radical": "Radicals", "part": "Parts", "word": "Your words"}
        out = ""
        for kind, found in groups.items():
            if found:
                shown = self.chips(found) if kind != "word" else self.word_list(found) if len(found) <= MAX_WORDS else self.word_chips(found)
                out += f'<section><details open><summary>{titles[kind]} ({len(found)})</summary>{shown}</details></section>'
        return out or f'<section class="n">Nothing found for “{escape(query)}”.</section>'

    def word_chips(self, words):
        """Only the words, for a long list. Hold the mouse over one for its reading and meaning."""
        return "".join(
            f'<button type="button" class="c" lang="ja" data-do="find:{escape(w)}" title="{escape(" · ".join(filter(None, (self.words[w][0], self.words[w][2]))))}">{escape(w)}</button> '
            for w in words
        )

    def html(self, query, picking=False):
        query = query.strip()
        if not query:
            return HELP
        if TAG.search(query):
            return self.tagged(query)
        parts, others, words = self.find(query)
        symbol_button = lambda c: f' <button type="button" class="u" data-do="symbol:{escape(c)}">Only the symbol {escape(c)}</button>'
        typed = f"<section>{symbol_button(query)}</section>" if picking and len(query) == 1 and query not in parts else ""
        config = settings()
        listed = "" if picking else self.exact(query, config)
        if typed and not (parts or words):
            return typed
        if not (parts or words or listed):
            return f'<section class="n">Nothing found for “{escape(query)}”.</section>'
        single = parts == [query]  # its words are listed under the kanji itself
        out = "" if single or not listed else f"<section>{listed}</section>"
        out += "" if single or not words else f'<section><div class="n">Your words ({len(words)})</div>{self.word_list(words)}</section>'
        config["dev_mode"] = config["dev_mode"] and not picking  # while picking, parts are links again
        sections = ""
        for part in parts:
            use = f'<div><button type="button" class="u" data-do="pick:{escape(part)}">Use {escape(part)}</button>'
            use += (symbol_button(part) if len(part) == 1 else "") + "</div>"
            extra = self.appears_in(part, len(parts) == 1)
            extra += f'<div class="a">{listed}</div>' if single and listed else ""
            links = kanji_links(part) if len(part) == 1 else ""
            sections += section(part, config, extra, is_word=single, top=links + (use if picking else ""))
        if others:
            sections += f'<section><div class="n">Similar names ({len(others)})</div>{self.chips(others[:MAX_WORDS])}</section>'
        sections = typed + sections
        # an English name is mostly about the part, a Japanese word about the word
        return out + sections if KANJI.search(query) or KANA.search(query) else sections + out


class SearchWindow(QDialog):
    def __init__(self):
        super().__init__(mw, Qt.WindowType.Window)
        self.setWindowTitle("RTK search")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(560, 760)
        self.index, self.history = Index(), []
        self.pick = None  # (kanji, its part to replace or "" to add one, search text to go back to or None)
        self.box = QLineEdit(placeholderText="Word, kanji, part, name or @tag")
        self.box.setClearButtonEnabled(True)
        self.back = QPushButton("Back", autoDefault=False, enabled=False)
        self.back.clicked.connect(self.go_back)
        self.web = AnkiWebView(self, "RTK search")
        self.web.set_bridge_command(lambda message: None, self)  # on_js_message handles the clicks
        self.web.stdHtml(STYLE + PAGE, context=self)
        self.timer = QTimer(self, singleShot=True, interval=250)  # wait for a pause in typing
        self.timer.timeout.connect(lambda: self.search())
        self.box.textChanged.connect(lambda: self.timer.start())
        self.box.returnPressed.connect(lambda: self.search())
        top = QHBoxLayout()
        top.addWidget(self.box)
        top.addWidget(self.back)
        self.banner = QLabel(wordWrap=True)
        self.remove = QPushButton("Remove it", autoDefault=False)
        self.remove.clicked.connect(lambda: finish_pick(""))
        self.cancel = QPushButton("Cancel", autoDefault=False)
        self.cancel.clicked.connect(self.end_pick)
        pick_row = QHBoxLayout()
        pick_row.addWidget(self.banner, 1)
        pick_row.addWidget(self.remove)
        pick_row.addWidget(self.cancel)
        layout = QVBoxLayout(self)
        layout.addLayout(pick_row)
        layout.addLayout(top)
        self.show_banner()
        layout.addWidget(self.web, 1)
        # finished sends the result code; Anki 26.11's cleanup() takes no arguments and raises on it
        self.finished.connect(lambda _result: self.web.cleanup())
        self.search()

    def search(self, keep=False):
        self.timer.stop()
        html = self.index.html(self.box.text(), picking=bool(self.pick))
        self.web.eval(f"show({json.dumps(html)}, {settings()['text_size']}, {json.dumps(keep)})")

    def look_up(self, query):
        self.box.setText(query)
        self.search()
        self.back.setEnabled(bool(self.history))

    def visit(self, query):
        if query != self.box.text():
            if self.box.text():
                self.history.append(self.box.text())
            self.look_up(query)

    def show_banner(self):
        for widget in (self.banner, self.remove, self.cancel):
            widget.setVisible(bool(self.pick))
        if self.pick:
            char, part, _ = self.pick
            name = (self.index.names.get(part) or [""])[0]
            what = f"Replace {part}{f' ({name})' if name and name != part else ''} in {char}" if part else f"Add a part to {char}"
            self.banner.setText(f"{what}: search for the right part, then click Use.")
            self.remove.setVisible(bool(part))

    def end_pick(self):
        """Back to what was here before, or close if the window was only opened to pick."""
        before, self.pick = self.pick[2], None
        if before is None:
            self.close()
        else:
            self.show_banner()
            self.look_up(before)

    def reload(self):
        self.index = Index()
        self.search(keep=True)

    def go_back(self):
        self.look_up(self.history.pop())


window = None


def show_search(query=None):
    global window
    if not window:
        window = SearchWindow()
        window.finished.connect(forget)
        window.show()
    window.raise_()
    window.activateWindow()
    if query:
        window.visit(query)
    window.box.setFocus()
    window.box.selectAll()


def start_pick(char, part):
    """Dev mode: choose what replaces a part of char, or with part "" what to add."""
    before = window.pick[2] if window and window.pick else window.box.text() if window else None
    show_search()
    window.pick = char, part, before
    window.show_banner()
    window.look_up("")


def show_symbol(part, char, kanji):
    edit = {key: value for key, value in EDITS.get(part, {}).items() if key != "symbol"}
    save_edit(part, edit if char == part else edit | {"symbol": char}, f"show {part} as {char} (clicked in {kanji})")


def pick_symbol(char):
    """Keep the part and its name, but show this character for it everywhere."""
    if not (window and window.pick and len(char) == 1):
        return
    kanji, part, _ = window.pick
    if not part:
        tooltip("Choose a part first: a symbol belongs to a part that is already there.", parent=window)
        return
    show_symbol(part, char, kanji)
    window.end_pick()
    refresh()


def finish_pick(new):
    """Put the chosen part in place, or with "" take the old one out."""
    if not (window and window.pick):
        return
    char, part, _ = window.pick
    if new and (new == char or new in window.index.holders(char)):
        tooltip(f"{new} is made of {char}, so it can't be a part of it.", parent=window)
        return
    written = lambda p: p.replace(" ", "_")
    items = parts_text(char).split()
    at = next((i for i, item in enumerate(items) if part and item.partition("×")[0] == written(part)), None)
    if part and at is None:
        tooltip(f"{part} is no longer a part of {char}.", parent=window)
        return
    if not part:
        items.append(written(new))
        action = f"add {new}"
    elif new:
        _, times, count = items[at].partition("×")
        items[at] = written(new) + times + count
        action = f"replace {part} with {new}"
    else:
        del items[at]
        action = f"remove {part}"
    if EDITS.get(new, {}).get("symbol") and len(new) == 1:  # the button said this character, so show it
        show_symbol(new, new, char)
    if " ".join(items) != parts_text(char):
        save_edit(char, EDITS.get(char, {}) | {"parts": " ".join(items)}, action)
    window.end_pick()
    refresh()


def forget(*_):
    global window
    window = None


def close_search():
    if window:
        window.close()


gui_hooks.profile_will_close.append(close_search)
