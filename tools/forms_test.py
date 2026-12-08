import sys
P,B,O=sys.argv[1:4]; sys.path[:0]=[P,B+"/addons21"]; sys.dont_write_bytecode=True
import anki.lang, aqt; anki.lang.set_lang("en")
class MW: pass
aqt.mw=MW(); import rtk_overlay as m
C={**m.DEFAULTS,"similar":False}  # that list needs a collection
has=lambda w:"Other forms" in m.panel(w,True,C)
assert has("人") and has("水[みず;a]") and has("<b>衣</b>") and has("八")
assert not any(map(has,["人間","水着","食べる","何","解","一","二人[ふたり]"]))
assert "reclining" in m.panel("𠂉",True,C) and "hairpin" in m.panel("𧘇",True,C) and not m.panel("😀",True,{**C,"word_frequency":False})  # outside the basic range
assert "umbrella" not in m.names_of("亻") and "grains of rice" not in m.names_of("氵") and "umbrella" in m.names_of("𠆢")
open(O,"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+m.panel("衣",True,C).replace("</details>\n","")); print("PASS forms")
