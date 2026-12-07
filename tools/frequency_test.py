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
SEP={**C,"word_box":True}; OFF={**C,"word_frequency":False}
h=m.panel("勝つ[かつ;a]",True,C); assert 'id="rtk-word"' not in h and h.index("#537")<h.index("victory")<h.index("#119")
h=m.panel("勝つ[かつ;a]",True,SEP); assert h.index("victory")<h.index('id="rtk-word"')<h.index("#537") and h.count("#537")==1
h=m.panel("勝つ",True,OFF); assert "#537" not in h and "#119" in h and h==m.panel("勝つ",True,{**OFF,"word_box":True})
assert "#119" not in m.panel("勝つ",True,{**C,"kanji_frequency":False})
tags=lambda w,**c:m.panel(w,True,{**OFF,"kanji_frequency":False,**c}).count("in the frequency list"); assert tags("勝")==0 and tags("勝",part_frequency=True)==4 and tags("休",part_frequency=True)==1,(tags("勝",part_frequency=True),tags("休",part_frequency=True))
K="すみません"; assert 'id="rtk"' in m.panel(K,False,C) and not m.panel(K,True,OFF) and 'id="rtk"' not in m.panel(K,True,SEP) and "rtk-word" in m.panel(K,True,SEP) and m.panel(K,False,SEP)==m.panel(K,True,SEP) and not m.panel("",True,C)
assert 'class="p fw"' not in m.panel("疒",True,C) and "Not in the frequency list" in m.panel("勝勝勝",True,C) and "<b>" not in f.word_rows("<b>x")
A=f.readings("隊長","anime"); assert A and A[0][1]!=f.readings("隊長")[0][1] and f"#{A[0][1]}<" in m.panel("隊長",True,{**C,"word_list":"anime"}) and m.panel("隊長",True,C)!=m.panel("隊長",True,{**C,"word_list":"anime"}); print("隊長",f.readings("隊長"),A)
assert '<details id="rtk-word" open' in m.panel("勝つ",True,SEP) and '<details id="rtk-word" onmouse' in m.panel("勝つ",True,{**SEP,"word_open":False})
box=lambda h:(" open" in h.split('id="rtk-word"')[1].split(">")[0],"rtk-box" in h)
assert box(m.panel("勝つ",False,SEP))==(True,True)  # the RTK box being closed changes nothing
for only,field,answer,want in ((True,"Word",False,(False,False)),(True,"Word",True,(True,True)),(False,"Word",False,(True,True)),(False,"Kanji",False,(False,False)),(False,"Kanji",True,(True,True))):
    c={**SEP,"open_only_on_answer":only}; m.hide_word(c,field,answer); assert box(m.panel("勝つ",answer,c))==want,(only,field,answer)
class AM: getConfig=lambda s,n:s.c
m.mw.addonManager=AM(); m.mw.pm=AM(); m.mw.pm.profile={}
for bad,want in (({},"global"),({"word_list":"anime"},"anime"),({"word_list":"x"},"global"),({"word_list":[]},"global")): m.mw.addonManager.c=bad; assert m.settings()["word_list"]==want
m.mw.addonManager.c={}; assert m.settings()["word_open"]
for x in ("false","true","false"): assert m.on_js_message((False,None),"rtk-box:"+x,None)==(True,None) and m.settings()["word_open"]==(x=="true") and m.OPEN_KEY not in m.mw.pm.profile
t=time.time(); f.readings("どっきょぼう"); print("slowest lookup ms",round(1000*(time.time()-t)))
for name,w,c in (("","勝つ",C),("-all","勝つ",{**SEP,"part_frequency":True}),("-small","勝つ",{**SEP,"word_open":False}),("-kana",K,C)):
    open(O.replace(".html",name+".html"),"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+m.panel(w,True,c))
print("PASS frequency")
