"""Your own words, read from the decks, the kanji in them that are easy to mix up, and which decks have a kanji."""
import math
import re
from collections import Counter
from functools import cache
from html import escape

from anki.utils import ids2str, strip_html
from aqt import mw

from . import ANSWER_FIELDS, KANJI, RADICALS, RTK, linked_field, settings, tree

MAX_SIMILAR, MIN_SCORE = 4, 0.5
# look alike without sharing parts
GROUPS = """観勧歓権 遠園 根眼限銀 土士 未末 千干 人入八 大犬太 日目白曰 己已巳 牛午 石右 名各 問間聞 力刀 九丸 水氷永 木本 王玉主 夫失矢天
貝見具 鳥島烏 冷治 待侍持 輪輸 綱網 緑縁録 微徴 幣弊 爪瓜 季委 享亨 衰哀衷 遣遺 困因囚 申甲由 住往 若苦 右左 北比 考老 活話 住注
旅族 墓暮幕 字学 使便 体休 料科 続読 雪雷電  万方 血皿 全金 思恩 買貸 手毛 小少 氏民 内肉 今令 免兔 斤斥 専博 壊壌懐""".split()


@cache
def read_decks():
    """({word: (reading, romaji, meaning)}, {kanji: notes about only it}, {kanji: notes with a longer word that has it}).

    Kept until something calls read_decks.cache_clear().
    """
    words, alone, inside, fields, linked = {}, {}, {}, settings()["fields"], {}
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
        if linked[key] in ANSWER_FIELDS:  # single kanji are not words
            continue
        first = lambda *names: next((strip_html(note[f]).strip() for f in names if f in note and note[f]), "")
        row = (
            first("Word Hiragana", "Reading"),
            first("Word Romaji", "Romaji"),
            first("Word Meaning", "Meaning", "English", "Sentence Meaning"),
        )
        if word and (word not in words or not words[word][0]):
            words[word] = row
    return words, alone, inside


def my_words():
    return read_decks()[0]


def in_decks(char):
    """[(deck, kanji it has a card for or "" for words with it, how many notes, how many of them studied)]"""
    _, alone, inside = read_decks()
    main = RADICALS.get(char, (char,))[0]
    single = char if char in alone else main  # 扌 is on the card for 手
    found = []
    for about, notes in ((single, alone.get(single)), ("", inside.get(char))):
        if notes:  # the status is read each time, so it is right after every review
            rows = mw.col.db.all(
                "select deck, count(), sum(studied) from (select case when odid then odid else did end as deck, max(type != 0) as studied"
                f" from cards where nid in {ids2str(notes)} group by deck, nid) group by deck"
            )
            found += sorted((mw.col.decks.name(deck), about, count, studied) for deck, count, studied in rows)
    return found


def decks_text(char):
    """Kanji Radical (card for 手, studied) · Manabi (9 words, 7 studied)"""
    def one(deck, about, count, studied):
        name = deck.split("::")[-1]
        if not about:
            return f"{name} ({count} word{'s' * (count != 1)}, {studied} studied)"
        return f"{name} ({f'card for {about}, ' if about != char else ''}{'studied' if studied else 'not studied'})"

    return " · ".join(one(*row) for row in in_decks(char))


def deck_tag(char, short=False):
    """✓ if you have studied a card with it, "new" if you only have the card; nothing if it is in none of your decks."""
    found = in_decks(char)
    if not found:
        return ""
    studied = any(row[3] for row in found)
    text = ("✓" if studied else "new") if short else ("✓ studied" if studied else "in my decks, new")
    return f' <span class="r{" have" if studied else ""}" title="{escape(decks_text(char))}">{text}</span>'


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
