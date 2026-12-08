"""How common a word or kanji is.

word_frequency.csv and word_frequency_anime.csv: Word,Form,Rank (the form is the reading); kanji_frequency.csv: Kanji,Rank. 1 is the most common.
They are the Global, Anime and Kanji lists from SOURCE.
"""
import re
from functools import cache, lru_cache
from html import escape
from pathlib import Path

SOURCE = "https://jiten.moe/frequency-dictionaries"
HERE = Path(__file__).parent
WORD_LISTS = {"global": "word_frequency.csv", "anime": "word_frequency_anime.csv"}
RATINGS = ("very common", "common", "less common", "rare", "very rare")
WORD_STEPS, KANJI_STEPS = (2000, 6000, 15000, 40000), (500, 1000, 2000, 3000)  # the last rank with each rating
MAX_READINGS = 5


@cache
def word_file(word_list):
    return (HERE / WORD_LISTS[word_list]).read_bytes()


@cache
def kanji_ranks():
    lines = (HERE / "kanji_frequency.csv").read_text(encoding="utf8").splitlines()[1:]
    return {kanji: int(rank) for kanji, rank in (line.split(",") for line in lines)}


def tag(rank, steps, short=False):
    level = sum(rank > step for step in steps)
    return f'<span class="r f{level}" title="{RATINGS[level]}: number {rank} in the frequency list">{"" if short else RATINGS[level] + " · "}#{rank}</span>'


def kanji_tag(char, short=False):
    rank = kanji_ranks().get(char)
    return " " + tag(rank, KANJI_STEPS, short) if rank else ""


@cache
def readings(word, word_list="global"):
    """[(reading, rank)], the most common first."""
    # ponytail: searches the whole file, about 30 ms; an index would be faster but takes 100 MB of memory
    found = re.findall(rb"\n" + re.escape(word.encode()) + rb",([^,\n]*),(\d+)", word_file(word_list))
    best = {}
    for reading, rank in found:
        best[reading.decode()] = min(int(rank), best.get(reading.decode(), int(rank)))
    return sorted(best.items(), key=lambda item: item[1])


def matches(query, word_list="global"):
    """[((word, reading), rank)] for the words written or read exactly like this, the most common first."""
    data = word_file(word_list)
    best = {(query, reading): rank for reading, rank in readings(query, word_list)}
    for hit in re.finditer(rb"," + re.escape(query.encode()) + rb",(\d+)", data):  # とく -> 解く, 得
        key = data[data.rfind(b"\n", 0, hit.start()) + 1 : hit.start()].decode(), query
        best[key] = min(int(hit[1]), best.get(key, int(hit[1])))
    return sorted(best.items(), key=lambda item: item[1])


@lru_cache(maxsize=1)
def ranks_of(words, word_list):
    """{word: {reading: rank}} for a frozenset of words, in one pass through the list."""
    found = {}
    for line in word_file(word_list).decode().splitlines()[1:]:
        word, reading, rank = line.split(",")
        if word in words:
            best = found.setdefault(word, {})
            best[reading] = min(int(rank), best.get(reading, int(rank)))
    return found


def spelled(text, word_list="global"):
    """The words in a field, as they are in the list."""
    return [text] if readings(text, word_list) else bare(text)


def bare(text):
    """失敗(する) -> 失敗, やはり・やっぱり -> both, ～風に -> 風に."""
    text = re.sub(r"[(（].*?[)）]|[~～〜…]", "", text)
    return list(dict.fromkeys(w.strip() for w in re.split("[・/／、,]", text) if w.strip()))


def word_rows(text, word_list="global", extra=lambda word: ""):
    """HTML with every reading of the word and how common it is, and extra(word) after the first one; "" for a lone kanji or shape that is no word by itself."""
    rows = ""
    for word in spelled(text, word_list) if text else ():
        found = readings(word, word_list)
        if not found and len(word) == 1:
            continue
        more = extra(word)
        lines = "".join(
            f'<div class="p"><span class="m">{escape(reading) if reading != word else ""}{more if i == 0 else ""}</span>{tag(rank, WORD_STEPS)}</div>'
            for i, (reading, rank) in enumerate(found[:MAX_READINGS])
        )
        rows += f'<section class="p fw"><span class="kw" lang="ja">{escape(word)}</span><div class="m" lang="ja">{lines or "<span class=n>Not in the frequency list</span>" + more}</div></section>'
    return rows
