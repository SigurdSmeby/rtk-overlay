"""Your own words, read from the decks, and the kanji in them that are easy to mix up."""
import math
import re
from collections import Counter
from functools import cache

from anki.utils import strip_html
from aqt import mw

from . import ANSWER_FIELDS, KANJI, RTK, linked_field, settings, tree

MAX_SIMILAR, MIN_SCORE = 4, 0.5
# look alike without sharing parts
GROUPS = """観勧歓権 遠園 根眼限銀 土士 未末 千干 人入八 大犬太 日目白曰 己已巳 牛午 石右 名各 問間聞 力刀 九丸 水氷永 木本 王玉主 夫失矢天
貝見具 鳥島烏 冷治 待侍持 輪輸 綱網 緑縁録 微徴 幣弊 爪瓜 季委 享亨 衰哀衷 遣遺 困因囚 申甲由 住往 若苦 右左 北比 考老 活話 住注
旅族 墓暮幕 字学 使便 体休 料科 続読 雪雷電  万方 血皿 全金 思恩 買貸 手毛 小少 氏民 内肉 今令 免兔 斤斥 専博 壊壌懐""".split()


@cache
def my_words():
    """{word: (reading, romaji, meaning)}. Kept until something calls my_words.cache_clear()."""
    words, fields, linked = {}, settings()["fields"], {}
    for note_id, deck_id in mw.col.db.all(
        "select nid, min(case when odid then odid else did end) from cards group by nid order by nid"
    ):
        note = mw.col.get_note(note_id)
        key = deck_id, note.mid
        if key not in linked:
            linked[key] = linked_field(deck_id, note, fields)
        if linked[key] in ANSWER_FIELDS or linked[key] not in note:  # single kanji are not words
            continue
        word = re.sub(r"\[.*?\]", "", strip_html(note[linked[key]])).strip()  # Migaku: 二人[ふたり;a]
        first = lambda *names: next((strip_html(note[f]).strip() for f in names if f in note and note[f]), "")
        row = (
            first("Word Hiragana", "Reading"),
            first("Word Romaji", "Romaji"),
            first("Word Meaning", "Meaning", "English", "Sentence Meaning"),
        )
        if word and (word not in words or not words[word][0]):
            words[word] = row
    return words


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
