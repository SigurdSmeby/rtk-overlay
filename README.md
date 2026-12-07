# RTK Overlay

An Anki add-on for learning Japanese. It shows a panel beside your card that explains every kanji in the word: its name, what it is made of, and stories to remember it by.

![A card for 朝 with the panel beside it](images/panel.png)

The names come from *Remembering the Kanji* (RTK). All kanji data is in the add-on, so it works offline. Your decks are only read, never changed.

## Install

You need a recent version of Anki. The add-on is made and tested with Anki 26.09 on Linux. It should work the same way on Windows, but that hasn't been tested yet.

### Windows

1. On this GitHub page, click **Code > Download ZIP**.
2. Right-click the downloaded file and choose **Extract All**.
3. Open the extracted folder until you see `__init__.py`. Go one step back and rename the folder that contains it to `rtk_overlay`.
4. In Anki, open **Tools > Add-ons** and click **View Files** with no add-on selected. This opens the add-on folder, normally `%APPDATA%\Anki2\addons21`.
5. Move the `rtk_overlay` folder there.
6. Restart Anki.

It is right when this file exists: `addons21\rtk_overlay\__init__.py`

### Linux

```sh
git clone git@github.com:SigurdSmeby/rtk-overlay.git ~/.local/share/Anki2/addons21/rtk_overlay
```

Then restart Anki. You can also download the ZIP and follow the Windows steps; the folder is `~/.local/share/Anki2/addons21`.

### Update

- **Installed with git:** run `git pull` in the `rtk_overlay` folder and restart Anki.
- **Installed from the ZIP:** close Anki and replace all files **except the `user_files` folder**. Your own stories and changes are saved there.

## The panel

The panel shows up by itself on cards with a field named `Word`, or `Kanji` if there is no `Word`. If your cards use another field, choose it in the [settings](#settings).

From top to bottom you see:

- **The kanji and its names.** White names are the main ones, gray names are extra.
- **Its parts**, and the parts inside those. Parts that have no character of their own, like "mist" in 朝, are shown as a drawing.
- **Stories.** The kanji's own name is orange and the names of its parts are blue.
- **Easy to mix up with:** kanji from your own words that look similar.

<img src="images/similar.png" alt="The panel for 待 with kanji that are easy to mix up" width="380">

| Click on | to |
|---|---|
| **RTK** at the top | open or close the panel |
| a kanji or part | look it up in the search window |
| **story** | read the stories for that part |
| a story | make it a favorite, so it comes first (click again to undo) |
| **More stories** | see the rest |
| **✎** | write your own story, or change names and parts |

## Search

Open it with **Ctrl+Shift+K** or **Tools > RTK search…**

You can type:

- a word: `解く` or `とく`
- a kanji or part: `解` or `氵`
- a name in English: `water` or `temple`

The results show the kanji, which other kanji use it, and your own words with it. Click anything to look that up, and **Back** to return.

<img src="images/search.png" alt="Search results for temple" width="480">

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

- **Panel width, text size and side:** how the panel looks.
- **Stories shown:** how many you see before "More stories".
- **Levels of parts:** "All" shows everything. With 1 you only see the direct parts, and **+ parts** opens the rest.
- **Open on the answer, close for the next word:** use this if the panel gives away too much on the question side.
- **Field with the kanji:** which field to use for each deck, or **Off** to hide the panel there.

## If something is wrong

- **No panel on a card:** check in the settings that the deck uses the right field, and that the field contains kanji.
- **The panel is only a small "RTK" button:** it is closed. Click it to open it.
- **Some characters are empty boxes:** your computer has no font for them. Install [Noto Sans CJK JP](https://github.com/notofonts/noto-cjk).

## Sources

- Structure: [the-kanji-map](https://github.com/gabor-kovacs/the-kanji-map), built on [KanjiVG](https://kanjivg.tagaini.net) (CC BY-SA 3.0), corrected by hand
- Names and stories: [rtk-search](https://github.com/hochanh/rtk-search)
- Drawings: [GlyphWiki](https://glyphwiki.org) and strokes from KanjiVG (CC BY-SA 3.0)

*Remembering the Kanji* is by James W. Heisig. The stories were written by other learners, and some are crude. Check the rights to the names and stories before making this repo public.
