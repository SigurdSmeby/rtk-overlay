"""The pencil button: your own story, names and parts for one kanji."""
from aqt import mw
from aqt.qt import QApplication, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QPlainTextEdit, QRadioButton
from aqt.utils import showWarning

from . import BASE, EDITS, PART_NAMES, RADICALS, RTK, names_of, parts_text, refresh, save_edit, set_shade, white_and_gray


def wrong_part(char, text):
    """The first thing in the parts field that can't be a part, or None."""
    for item in text.split():
        part, times, count = item.partition("×")
        name = part.replace("_", " ")
        known = name in RTK or name in PART_NAMES or name in RADICALS
        if not part or name == char or not known or times and not (count.isdecimal() and 2 <= int(count) <= 9):
            return item
    return None


def show_edit(char):
    edit, old_parts = dict(EDITS.get(char, {})), parts_text(char)
    old_names = " · ".join(", ".join(names) for names in white_and_gray(char, names_of(char)) if names)
    dialog = QDialog(QApplication.activeWindow() or mw)
    dialog.setWindowTitle(f"Edit {char}")
    dialog.resize(520, 340)
    form = QFormLayout(dialog)
    story = QPlainTextEdit(edit.get("story", ""))
    story.setPlaceholderText("Your own story. It is always shown first.")
    story.setTabChangesFocus(True)
    names, parts = QLineEdit(old_names), QLineEdit(old_parts)
    form.addRow("My story:", story)
    form.addRow("Names:", names)
    form.addRow("", QLabel("Separated by commas. White names first, then a · and the gray ones."))
    form.addRow("Parts:", parts)
    form.addRow("", QLabel("Separated by spaces, only the direct parts. Twice the same: 木×2"))
    kinds = QDialogButtonBox.StandardButton
    buttons = QDialogButtonBox(kinds.Save | kinds.Cancel | kinds.Reset)
    reset = buttons.button(kinds.Reset)
    reset.setText("Back to original")
    reset.setEnabled(edit != BASE.get(char, {}))
    form.addRow(buttons)

    def finish(new):
        if new != EDITS.get(char, {}):
            save_edit(char, new)
            refresh()
        dialog.accept()

    def save():
        parts_now = parts.text().replace("　", " ").strip()
        bad = wrong_part(char, parts_now)
        if bad:
            showWarning(f"“{bad}” is not a part I know. Nothing is saved yet.", parent=dialog)
            return
        edit.pop("story", None)
        if story.toPlainText().strip():
            edit["story"] = story.toPlainText().strip()
        if names.text().strip(" ,") != old_names:  # unchanged fields keep following the original
            white, dot, gray = names.text().partition("·")
            white, gray = ([n.strip() for n in side.split(",") if n.strip()] for side in (white, gray.replace("·", ",")))
            edit.pop("names", None)
            edit.pop("white", None)
            edit.pop("shades", None)  # the field already shows them
            if white or gray:
                edit.update(names=white + gray, white=len(white) if dot and white else 1)
        if parts_now.split() != old_parts.split():
            edit["parts"] = " ".join(parts_now.split())
        finish(edit)

    buttons.accepted.connect(save)
    buttons.rejected.connect(dialog.reject)
    reset.clicked.connect(lambda: finish({}))
    story.setFocus()
    dialog.exec()


def show_new_name(part):
    """Dev mode: a completely new name for a kanji or part, white or gray."""
    dialog = QDialog(QApplication.activeWindow() or mw)
    dialog.setWindowTitle(f"New name for {part}")
    form = QFormLayout(dialog)
    name, white, gray = QLineEdit(), QRadioButton("White"), QRadioButton("Gray")
    white.setChecked(True)
    form.addRow("Name:", name)
    form.addRow("Show it in:", white)
    form.addRow("", gray)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    form.addRow(buttons)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    name.setFocus()
    if dialog.exec():
        shade = "white" if white.isChecked() else "gray"
        for new in filter(None, (n.strip() for n in name.text().replace("·", ",").split(","))):
            set_shade(part, new, shade, f"new name {new} ({shade})")
