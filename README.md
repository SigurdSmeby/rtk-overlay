# RTK Overlay

An Anki add-on for learning Japanese. It shows a panel beside your card that explains every kanji in the word: its name, what it is made of, and stories to remember it by. It also shows how common the word and its kanji are.

![A card for 朝 with the panel beside it](images/panel.png)

Here the word has its own box, the parts have ratings, and words and kanji you have studied are tagged. These are off at first, and you can turn them on in the [settings](#settings).

The names come from *Remembering the Kanji* (RTK). All data is in the add-on, so it works offline. Your decks are only read, never changed.

## Install

1. In Anki, open **Tools > Add-ons** and click **Get Add-ons…**
2. Paste this code and click **OK**:

   ```
   192452653
   ```

3. Restart Anki.

You can also see it on [AnkiWeb](https://ankiweb.net/shared/info/192452653).

You need a recent version of Anki. The add-on is made and tested with Anki 26.09 on Linux. It should work the same way on Windows and Mac, but that hasn't been tested yet.

**Update:** open **Tools > Add-ons** and click **Check for Updates**. Your own stories and changes are kept.

## The panel

The panel shows up by itself on cards with a field named `Word`, or `Kanji` if there is no `Word`. If your cards use another field, choose it in the [settings](#settings).

From top to bottom you see:

- **The word and its readings**, with [how common](#how-common-a-word-is) each one is.
- **The kanji and its names**, with how common the kanji is. White names are the main ones, gray names are extra.
- **Its parts**, and the parts inside those. Parts that have no character of their own, like "mist" in 朝, are shown as a drawing.
- **Stories.** The kanji's own name is orange and the names of its parts are blue.
- **Easy to mix up with:** kanji from your own words that look similar.

A word with only kana, like すみません, just shows the word.

<img src="images/similar.png" alt="The panel for 待 with kanji that are easy to mix up" width="380">

| Click on | to |
|---|---|
| **RTK** at the top | open or close the panel |
| a kanji or part | look it up in the search window |
| **story** | read the stories for that part |
| a story | make it a favorite, so it comes first (click again to undo) |
| **More stories** | see the rest |
| **✎** | write your own story, or change names and parts |

## How common a word is

The number is the place in a frequency list, so #1 is the most common. The color and text give a quick rating:

| Rating | Word | Kanji |
|---|---|---|
| very common | #1 to #2000 | #1 to #500 |
| common | to #6000 | to #1000 |
| less common | to #15000 | to #2000 |
| rare | to #40000 | to #3000 |
| very rare | the rest | the rest |

For words you can choose between two lists in the [settings](#settings): **Global**, or **Anime** if that is what you mostly watch. The lists come from [jiten.moe](https://jiten.moe/frequency-dictionaries).

## Search

Open it with **Ctrl+Shift+K** or **Tools > RTK search…**

You can type:

- a word: `解く` or `とく`
- a kanji or part: `解` or `氵`
- a name in English: `water` or `temple`

- a tag, to list everything of one kind:

| Tag | Shows |
|---|---|
| `@kanji` | all kanji, the most common first |
| `@radical` | all radicals and their other forms |
| `@part` | everything that is a part of a kanji |
| `@word` | all your words |
| `@studied` | what you have studied |
| `@new` | what is in your decks, but not studied yet |

You can use several tags together, or tags with text: `@kanji @studied`, `@new water`, or `@studied 寺` for what you have studied with 寺 in it. The start of a tag is enough, like `@rad`.

The results show the kanji, which other kanji use it, and your own words with it and how common they are. If you type a Japanese word, you also get up to five words from the frequency list that you have no card for. They must be written or read exactly like what you typed. Behind each of your words are the decks it is in, and behind the kanji at the top the kanji decks that have it. Click a deck to open the card in Anki's browser. Click anything to look that up, and **Back** to return.

<img src="images/search.png" alt="The search window with 寺: its parts, a story, similar kanji, kanji that use it and words with it" width="480">

## Your own stories and names

Click the pencil **✎** in the panel.

![The pencil window for 朝](images/edit.png)

- **My story** is always shown first.
- **Names** are separated by commas. Put a `·` between the white and the gray ones.
- **Parts** are separated by spaces. Write `木×2` for two of the same, and `_` instead of a space in a name: `tail_feathers`.

**Back to original** removes everything you changed for that kanji, including your story and favorites.

## Dev mode

Dev mode is for fixing mistakes quickly while you study. Turn it on in the settings. Everything you can change then gets a dotted border.

<img src="images/dev-mode.png" alt="The panel for 朝 in dev mode" width="380">

| Click on | to |
|---|---|
| a part's character | replace or remove it, or change only its symbol |
| **+ part** | add a part |
| a name | switch it between white and gray |
| **+ name** | add a name |
| a word in a story | change its color |
| ☆ | make the story a favorite |
| **revert** | undo your changes to that kanji or part |
| **dev: on** | switch to the normal view and back |

A change to a part shows up in every kanji that uses it.

## Settings

Open them with **Tools > RTK Overlay settings…**

![The settings window](images/settings.png)

**Panel**

- **Width, text size and side:** how the panel looks.
- **Open on the answer, close for the next word:** use this if the panel gives away too much on the question side.

**Kanji**

- **Stories shown:** how many you see before "More stories", from 0 to all.
- **Levels of parts:** "All" shows everything. With 1 you only see the direct parts, and with 0 only the kanji itself. **+ parts** opens the rest.
- **Other forms** and **easy to mix up:** turn these lists on or off.

**Frequency**

- **Each kanji, parts and the word:** choose where you want to see how common something is. Parts only get a number if they are also kanji, like 力 in 勝.
- **Separate box:** moves the word from the top of the panel to its own box below. Click **Word** to open or close that box.
- **Word list:** Global or Anime.

**Decks**

- **Show "studied" on words I have studied:** puts the tag on words in the panel and in the search.
- **Show "studied" on kanji I have studied:** puts the tag on a kanji if you have studied a word with it. If you have only studied it in a kanji or radical deck, the tag is **kanji**.
- **Only if I studied the kanji itself in a kanji/radical deck:** then words don't count for the kanji. If you have studied 成功, but not 成 itself, 成 gets no tag.
- **Kanji/radicals:** mark the decks that teach single kanji or radicals. Decks with a `Kanji` or `Radical` field are marked from the start.
- **Field with the kanji:** which field to use for each deck, or **Off** to hide the panel there.

**Dev mode** is explained [above](#dev-mode).

## If something is wrong

- **No panel on a card:** check in the settings that the deck uses the right field.
- **The panel is only a small "RTK" button:** it is closed. Click it to open it.
- **Some characters are empty boxes:** your computer has no font for them. Install [Noto Sans CJK JP](https://github.com/notofonts/noto-cjk).

## Sources

- Structure: [the-kanji-map](https://github.com/gabor-kovacs/the-kanji-map), built on [KanjiVG](https://kanjivg.tagaini.net) (CC BY-SA 3.0), corrected by hand
- Names and stories: [rtk-search](https://github.com/hochanh/rtk-search)
- Frequency: the Global, Anime and Kanji lists from [jiten.moe](https://jiten.moe/frequency-dictionaries)
- Drawings: [GlyphWiki](https://glyphwiki.org) and strokes from KanjiVG (CC BY-SA 3.0)

*Remembering the Kanji* is by James W. Heisig. The stories were written by other learners, and some are crude.
