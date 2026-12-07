import sys
P,B,O=sys.argv[1:4]; sys.path[:0]=[P,B+"/addons21"]; sys.dont_write_bytecode=True
import time,anki.lang, aqt; anki.lang.set_lang("en")
class MW: pass
aqt.mw=MW(); import rtk_overlay as m, rtk_overlay.frequency as f
C={**m.DEFAULTS,"similar":False}
assert f.readings("勝つ")==[("かつ",537)] and f.readings("人")[0]==("ひと",65) and len(dict(f.readings("人")))==len(f.readings("人")) and f.readings("の")[0][1]==1
assert f.readings("Word")==[("Form","Rank")] or not f.readings("Word"); assert not f.readings("勝") or f.readings("勝")[0][0]!="つ"
assert f.spelled("失敗(する)")==["失敗"] and f.spelled("やはり・やっぱり")==["やはり","やっぱり"] and f.spelled("～風に")==["風に"] and not f.readings("x.*")
assert "very common · #1<" in f.kanji_tag("人") and not f.kanji_tag("龹") and "very rare" in f.kanji_tag("頫")
h=m.panel("勝つ[かつ;a]",True,C); assert 'id="rtk-word"' in h and "#537" in h and h.index('id="rtk"')<h.index('id="rtk-word"')
off=m.panel("勝つ",True,{**C,"frequency":False}); assert "rtk-word" not in off and "· #" not in off and 'id="rtk"' in off
assert 'id="rtk"' not in m.panel("すみません",True,C) and "rtk-word" in m.panel("すみません",True,C) and not m.panel("すみません",False,C) and not m.panel("",True,C)
assert "rtk-word" not in m.panel("疒",True,C) and "Not in the frequency list" in m.panel("勝勝勝",True,C) and "<b>" not in f.word_box("<b>x")
t=time.time(); f.readings("どっきょぼう"); print("slowest lookup ms",round(1000*(time.time()-t)))
for name,w in (("",sys.argv[4] if len(sys.argv)>4 else "勝つ"),("-short","人"),("-kana","すみません")):
    open(O.replace(".html",name+".html"),"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+m.panel(w,True,C))
print("PASS frequency")
