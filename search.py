"""Search window: look up a word, kanji, part or RTK name and see where it appears."""
import json
import re
import unicodedata
from collections import defaultdict
from html import escape

from anki.utils import strip_html
from aqt import gui_hooks, mw
from aqt.qt import QDialog, QHBoxLayout, QLineEdit, QPushButton, Qt, QTimer, QVBoxLayout
from aqt.webview import AnkiWebView

from . import (
    KANJI,
    KANJI_FIELDS,
    KANJI_NOTE,
    PART_NAMES,
    RTK,
    STYLE,
    kanji_notes,
    linked_field,
    names_of,
    radical_deck,
    section,
    settings,
    tree,
)

KANA = re.compile(r"[ぁ-ヿ]")
MAX_SECTIONS, MAX_WORDS = 6, 100

PAGE = """<style>
body{margin:0}
#rtk.search{position:static;width:auto;max-height:none;border:0;border-radius:0;box-shadow:none;min-height:100vh}
#rtk .a{margin-top:10px}
#rtk [data-q]{opacity:1;font-size:calc(var(--f)*1.33);padding:1px 4px}
#rtk .o{opacity:.45}
#rtk .w{display:flex;gap:10px;align-items:baseline}
#rtk .w [data-q]{font-size:calc(var(--f)*1.13)}
#rtk .p .g{cursor:pointer}
</style><div id="rtk" class="search"></div><script>
const box = document.getElementById("rtk");
function show(html, size) { box.style.setProperty("--f", size + "px"); box.innerHTML = html; scrollTo(0, 0); }
box.onclick = e => {
  const hit = e.target.closest("[data-q], .p .g"), q = hit && (hit.dataset.q || hit.textContent);
  if (q) pycmd("find:" + q);
};
</script>"""

HELP = (
    '<section class="n">Type a word (解く, とく), a kanji or part (解, 氵), or a name in English '
    "(water, Socrates). Click anything in the results to look that up.</section>"
)


def plain(name):
    """Mr. T -> mr t, so punctuation and capitals don't matter."""
    return re.sub(r"[^\w ]", "", name.lower()).strip()


class Index:
    """Everything that can be searched. Built when the window opens, so it has your newest cards."""

    def __init__(self):
        self.radicals = radical_deck()
        self.used_in = defaultdict(set)  # part, or name of a shape without a character -> kanji, at any depth

        def walk(kanji, level):
            for glyph, part_names, children in level:
                self.used_in[glyph or part_names[0]].add(kanji)
                walk(kanji, children)

        for char, (keyword, _, _) in RTK.items():
            if keyword:  # skip shapes that only exist as parts
                walk(char, tree(char))
        notes = {n["Kanji"]: n for n in map(mw.col.get_note, mw.col.find_notes(f'"note:{KANJI_NOTE}"'))}
        self.names = {p: names_of(p, notes.get(p), self.radicals) for p in {**RTK, **PART_NAMES, **notes, **self.radicals}}

        self.words = {}  # word -> (reading, romaji, meaning)
        fields, linked = settings()["fields"], {}
        for note_id, deck_id in mw.col.db.all(
            "select nid, min(case when odid then odid else did end) from cards group by nid order by nid"
        ):
            note = mw.col.get_note(note_id)
            note_type = note.note_type()["name"]
            if note_type in KANJI_FIELDS:
                continue
            key = deck_id, note_type
            if key not in linked:
                linked[key] = linked_field(deck_id, note_type, fields)
            if linked[key] not in note:
                continue
            word = re.sub(r"\[.*?\]", "", strip_html(note[linked[key]])).strip()  # Migaku: 二人[ふたり;a]
            first = lambda *names: next((strip_html(note[f]).strip() for f in names if f in note and note[f]), "")
            row = (
                first("Word Hiragana", "Reading"),
                first("Word Romaji", "Romaji"),
                first("Word Meaning", "Meaning", "English", "Sentence Meaning"),
            )
            if word and (word not in self.words or not self.words[word][0]):
                self.words[word] = row
        self.word_count = defaultdict(int)
        for word in self.words:
            for char in set(word):
                self.word_count[char] += 1

    def find(self, query):
        """(parts and kanji to show, other matches, words)"""
        if len(query) > 1 or query not in self.names:
            query = unicodedata.normalize("NFKC", query)
        if KANJI.search(query) or KANA.search(query) or query in self.names and len(query) == 1:
            chars = [c for c in query if KANJI.match(c) or c in self.names and (len(query) == 1 or not KANA.match(c))]
            words = [w for w, (reading, _, _) in self.words.items() if query in w or query in reading]
            words.sort(key=lambda w: (query not in (w, self.words[w][0]), query not in w, len(w)))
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
            f'<button type="button" lang="ja" data-q="{escape(p)}" title="{escape(", ".join(self.names.get(p, [])))}"'
            f'{"" if self.word_count.get(p) else " class=o"}>{escape(p)}</button>'
            for p in parts
        )

    def word_list(self, words):
        rows = "".join(
            f'<div class="w"><button type="button" lang="ja" data-q="{escape(w)}">{escape(w)}</button><span>'
            f'<span class="n">{escape(self.words[w][0])}</span> {escape(self.words[w][2])}</span></div>'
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

        main = lambda p: self.radicals.get(p, (p,))[0]
        others = [p for p in self.used_in if p != part and main(p) == main(part)] if part in self.radicals else []
        out = ""
        for form in [part, *others]:
            kanji = sorted(self.used_in.get(form, set()) - {part}, key=lambda k: (-self.word_count.get(k, 0), k))
            title = f"Kanji with {form}" if form == part else f"Kanji with the form {form}"
            out += block(title, kanji, self.chips(kanji), is_open and form == part)
        words = sorted((w for w in self.words if part in w), key=len) if len(part) == 1 else []
        return out + block(f"Your words with {part}", words, self.word_list(words), is_open)

    def html(self, query):
        query = query.strip()
        if not query:
            return HELP
        parts, others, words = self.find(query)
        if not (parts or words):
            return f'<section class="n">Nothing found for “{escape(query)}”.</section>'
        single = parts == [query]  # its words are listed under the kanji itself
        out = "" if single or not words else f'<section><div class="n">Your words ({len(words)})</div>{self.word_list(words)}</section>'
        notes, config = kanji_notes([p for p in parts if KANJI.fullmatch(p)]), settings()
        sections = ""
        for part in parts:
            sections += section(part, notes.get(part), self.radicals, config, self.appears_in(part, len(parts) == 1))
        if others:
            sections += f'<section><div class="n">Similar names ({len(others)})</div>{self.chips(others[:MAX_WORDS])}</section>'
        # an English name is mostly about the part, a Japanese word about the word
        return out + sections if KANJI.search(query) or KANA.search(query) else sections + out


class SearchWindow(QDialog):
    def __init__(self):
        super().__init__(mw, Qt.WindowType.Window)
        self.setWindowTitle("RTK search")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(560, 760)
        self.index, self.history = Index(), []
        self.box = QLineEdit(placeholderText="Word, kanji, part or name")
        self.box.setClearButtonEnabled(True)
        self.back = QPushButton("Back", autoDefault=False, enabled=False)
        self.back.clicked.connect(self.go_back)
        self.web = AnkiWebView(self, "RTK search")
        self.web.set_bridge_command(self.on_click, self)
        self.web.stdHtml(STYLE + PAGE, context=self)
        self.timer = QTimer(self, singleShot=True, interval=250)  # wait for a pause in typing
        self.timer.timeout.connect(self.search)
        self.box.textChanged.connect(lambda: self.timer.start())
        self.box.returnPressed.connect(self.search)
        top = QHBoxLayout()
        top.addWidget(self.box)
        top.addWidget(self.back)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.web, 1)
        self.finished.connect(self.web.cleanup)
        self.search()

    def search(self):
        self.timer.stop()
        html = self.index.html(self.box.text())
        self.web.eval(f"show({json.dumps(html)}, {settings()['text_size']})")

    def look_up(self, query):
        self.box.setText(query)
        self.search()
        self.back.setEnabled(bool(self.history))

    def on_click(self, message):
        query = message.removeprefix("find:")
        if query != message and query != self.box.text():
            self.history.append(self.box.text())
            self.look_up(query)

    def go_back(self):
        self.look_up(self.history.pop())


window = None


def show_search():
    global window
    if not window:
        window = SearchWindow()
        window.finished.connect(forget)
        window.show()
    window.raise_()
    window.activateWindow()
    window.box.setFocus()
    window.box.selectAll()


def forget(*_):
    global window
    window = None


def close_search():
    if window:
        window.close()


gui_hooks.profile_will_close.append(close_search)
