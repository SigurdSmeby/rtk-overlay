"""Your own words, read from the decks, the kanji in them that are easy to mix up, and which decks have a kanji."""
import math
import re
from collections import Counter
from functools import cache
from html import escape

from anki.utils import ids2str, strip_html
from aqt import dialogs, mw

from .frequency import bare
from . import ANSWER_FIELDS, KANJI, RADICALS, RTK, linked_field, settings, tree

MAX_SIMILAR, MIN_SCORE = 4, 0.5
STUDIED = ' <span class="r have">studied</span>'
# look alike without sharing parts
GROUPS = """観勧歓権 遠園 根眼限銀 土士 未末 千干 人入八 大犬太 日目白曰 己已巳 牛午 石右 名各 問間聞 力刀 九丸 水氷永 木本 王玉主 夫失矢天
貝見具 鳥島烏 冷治 待侍持 輪輸 綱網 緑縁録 微徴 幣弊 爪瓜 季委 享亨 衰哀衷 遣遺 困因囚 申甲由 住往 若苦 右左 北比 考老 活話 住注
旅族 墓暮幕 字学 使便 体休 料科 続読 雪雷電  万方 血皿 全金 思恩 買貸 手毛 小少 氏民 内肉 今令 免兔 斤斥 専博 壊壌懐""".split()


@cache
def read_decks():
    """({word: (reading, romaji, meaning)}, {kanji: notes about only it}, {kanji: notes with a longer word that has it},
    {decks for single kanji, going by their field}, {word: its notes}, where 説明(する) is also under 説明).

    Kept until something calls read_decks.cache_clear().
    """
    words, alone, inside, kanji_decks, notes_of = {}, {}, {}, set(), {}
    fields, linked = settings()["fields"], {}
    for note_id, deck_id in mw.col.db.all(
        "select nid, min(case when odid then odid else did end) from cards group by nid order by nid"
    ):
        note = mw.col.get_note(note_id)
        key = deck_id, note.mid
        if key not in linked:
            linked[key] = linked_field(deck_id, note, fields)
        if linked[key] not in note:
            continue
        word = re.sub(r"\[.*?\]", "", strip_html(note[linked[key]])).strip()  # Migaku: 二人[ふたり;a]
        for char in {word} if len(word) == 1 else set(KANJI.findall(word)):
            (alone if char == word else inside).setdefault(char, set()).add(note_id)
        for written in {word, *bare(word)}:
            notes_of.setdefault(written, set()).add(note_id)
        if linked[key] in ANSWER_FIELDS:  # single kanji are not words
            kanji_decks.add(str(deck_id))
            continue
        first = lambda *names: next((strip_html(note[f]).strip() for f in names if f in note and note[f]), "")
        row = (
            first("Word Hiragana", "Reading"),
            first("Word Romaji", "Romaji"),
            first("Word Meaning", "Meaning", "English", "Sentence Meaning"),
        )
        if word and (word not in words or not words[word][0]):
            words[word] = row
    return words, alone, inside, kanji_decks, notes_of


def my_words():
    return read_decks()[0]


def marked_decks():
    """Ids of the kanji and radical decks: the ones marked in the settings, or going by their field if you never saved any."""
    marked = settings()["kanji_decks"]
    return read_decks()[3] if marked is None else set(marked)


def is_marked(deck, marked):
    return bool(marked & {str(deck), *(str(d["id"]) for d in mw.col.decks.parents(deck))})


def in_decks(char):
    """[(deck id, is it a kanji deck, kanji it has a card for or "" for words with it, its notes {id: studied})], word decks first"""
    _, alone, inside, *_ = read_decks()
    main = RADICALS.get(char, (char,))[0]
    single = char if char in alone else main  # 扌 is on the card for 手
    marked, found = marked_decks(), []
    for about, notes in ((single, alone.get(single)), ("", inside.get(char))):
        decks = {}  # the status is read each time, so it is right after every review
        for deck, note, studied in mw.col.db.all(
            "select case when odid then odid else did end as deck, nid, max(type != 0)"
            f" from cards where nid in {ids2str(notes or ())} group by deck, nid"
        ):
            decks.setdefault(deck, {})[note] = studied
        for deck, found_notes in decks.items():
            is_kanji = is_marked(deck, marked)
            if is_kanji or about in ("", char):  # the word 手 has no 扌 in it
                found.append((deck, is_kanji, about, found_notes))
    return sorted(found, key=lambda row: (row[1], mw.col.decks.name(row[0]), row[2] == ""))


def describe(char, about, notes):
    if not about:
        return f"{len(notes)} word{'s' * (len(notes) != 1)}, {sum(notes.values())} studied"
    return (f"card for {about}, " if about != char else "") + ("studied" if any(notes.values()) else "not studied")


def deck_link(deck, notes):
    """The start of the deck's name. A click shows the cards of these notes in Anki's browser."""
    full = mw.col.decks.name(deck)
    name = full.split("::")[-1]
    name = name if len(name) <= 8 else name[:8].rstrip() + "…"
    return f'<button type="button" class="deck" data-do="cards:{deck}&#9;{",".join(map(str, notes))}" title="Show in {escape(full)}">{escape(name)}</button>'


def kanji_decks_html(char):
    """The decks that have it, but not as one of your words: those have their own links."""
    found = in_decks(char)
    if not found:
        return '<div class="n">Not in your decks</div>'
    links = [
        f'{deck_link(deck, notes)} <span class="n">{describe(char, about, notes)}</span>'
        for deck, is_kanji, about, notes in found
        if is_kanji or about and about not in my_words()
    ]
    return f'<div><span class="n">Kanji decks:</span> {" · ".join(links)}</div>' if links else ""


def word_decks(word):
    """{deck id: {note: studied}} for the cards of this word, without the kanji decks"""
    marked, decks = marked_decks(), {}
    for deck, note, studied in mw.col.db.all(
        "select case when odid then odid else did end as deck, nid, max(type != 0)"
        f" from cards where nid in {ids2str(read_decks()[4].get(word, ()))} group by deck, nid"
    ):
        decks.setdefault(deck, {})[note] = studied
    return {deck: notes for deck, notes in decks.items() if not is_marked(deck, marked)}


def word_links(word):
    decks = word_decks(word)
    return "".join(" " + deck_link(deck, decks[deck]) for deck in sorted(decks, key=mw.col.decks.name))


def show_cards(deck, notes):
    """Open Anki's browser with one card for each note."""
    ids = [int(n) for n in notes.split(",")]
    cards = mw.col.db.list(
        f"select id from cards where nid in {ids2str(ids)} and (did = ? or odid = ?) group by nid having ord = min(ord)", int(deck), int(deck)
    )
    if cards:
        dialogs.open("Browser", mw, card=mw.col.get_card(cards[0]), search=(f"cid:{','.join(map(str, cards))}",))


def deck_tag(char):
    """studied if you have studied a word with this kanji, kanji if you have only studied it in a kanji deck.

    With the setting kanji_decks_only: studied if you have studied it in a kanji deck, words don't count.
    """
    where = {is_kanji for _, is_kanji, _, notes in in_decks(char) if any(notes.values())}
    if settings()["kanji_decks_only"]:
        return STUDIED if True in where else ""
    if not where:
        return ""
    return STUDIED if False in where else ' <span class="r" title="Studied in a kanji deck, but not in a word">kanji</span>'


def word_tag(word):
    """studied if you have studied a card for this word, outside the kanji decks."""
    return STUDIED if any(any(notes.values()) for notes in word_decks(word).values()) else ""


def all_studied():
    """({kanji or part: studied}, {word: studied}) for everything in your decks, by the same rules as the tags but in one go."""
    _, alone, inside, _, notes_of = read_decks()
    marked, only_kanji_decks = marked_decks(), settings()["kanji_decks_only"]
    in_kanji, in_words, kinds = {}, {}, {}  # {note: studied} for its cards in the kanji decks, and in the others
    for deck, note, studied in mw.col.db.all(
        "select case when odid then odid else did end as deck, nid, max(type != 0) from cards group by deck, nid"
    ):
        if deck not in kinds:
            kinds[deck] = in_kanji if is_marked(deck, marked) else in_words
        kinds[deck][note] = kinds[deck].get(note) or bool(studied)

    def status(*pairs):
        found = [notes[n] for ids, notes in pairs for n in ids if n in notes]
        return any(found) if found else None

    chars, words = {}, {}
    for char in {*alone, *inside, *RADICALS}:
        own = alone.get(char) or ()
        pairs = [(own or alone.get(RADICALS.get(char, (char,))[0], ()), in_kanji), (inside.get(char, ()), in_kanji)]
        if not only_kanji_decks:
            pairs += [(own, in_words), (inside.get(char, ()), in_words)]
        chars[char] = status(*pairs)
    for word in my_words():
        words[word] = status((notes_of.get(word, ()), in_words))
    return chars, words


@cache
def shapes():
    """({kanji: itself and all parts in it}, {part: weight}); a part in few kanji weighs more than a common one."""
    def inside(level):
        return {x for glyph, names, children in level for x in {glyph or names[0]} | inside(children)}

    found = {k: {k} | inside(tree(k)) for k in RTK if KANJI.fullmatch(k)}
    count = Counter(part for parts in found.values() for part in parts)
    return found, {part: math.log(len(found) / n) for part, n in count.items()}


def similar(char):
    """Kanji in your words that look like this one, the closest first."""
    found, weight = shapes()
    mine = set(KANJI.findall("".join(my_words()))) - {char}
    if char not in found:
        return []
    same_group = [k for group in GROUPS if char in group for k in group if k in mine]
    main_parts = lambda k: {k} | {part for part, _ in RTK[k][2] if part}
    own, scores = found[char] - {char}, {}
    for other in mine & found.keys():
        parts = found[other] - {other}
        shared = (own & parts) | ({char} & parts) | ({other} & own)
        if main_parts(char) & main_parts(other):  # 待 and 持 both have 寺; a match deep inside is not enough
            total = sum(weight[p] for p in own | parts)
            scores[other] = sum(weight[p] for p in shared) / total
            if other in own or char in parts:  # 角 is in 解, but they are rarely confused
                scores[other] *= 0.75
    close = sorted((k for k, score in scores.items() if score >= MIN_SCORE), key=lambda k: (-scores[k], k))
    return list(dict.fromkeys(same_group + close))[:MAX_SIMILAR]
