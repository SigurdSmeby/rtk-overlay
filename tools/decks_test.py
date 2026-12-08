import sys,re,time
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
import rtk_overlay.words as w, rtk_overlay.search as s
cfg={"fields":dict(eval(sys.argv[6])) if len(sys.argv)>6 else {}}; mw.addonManager=type("AM",(),{"getConfig":lambda s,n:cfg})(); w.read_decks.cache_clear()
t=time.time(); w.read_decks(); print("read s",round(time.time()-t,2))
# a small deck of our own in the test collection
c=mw.col; did=c.decks.id("RTKTEST::Words"); kid=c.decks.id("RTKTEST::Single"); mt=c.models.new("RTKTESTNOTE")
for f in ("Word","Reading"): c.models.add_field(mt,c.models.new_field(f))
tm=c.models.new_template("a"); tm["qfmt"]="{{Word}}"; tm["afmt"]="x"; c.models.add_template(mt,tm); c.models.add(mt); mt=c.models.by_name("RTKTESTNOTE")
def add(x,d): n=c.new_note(mt); n["Word"]=x; c.add_note(n,d); return n.cards()[0]
a,b,k=add("龘龘[よみ]",did),add("龘x",did),add("龘",kid); h=add("𪚥",kid); w.read_decks.cache_clear()
name=c.decks.name; mine=lambda ch:[(name(d),k,ab,len(ns),sum(ns.values())) for d,k,ab,ns in w.in_decks(ch) if name(d).startswith("RTKTEST")]
K=[str(kid)]; cfg["kanji_decks"]=K; tag=lambda ch:re.sub("<[^>]+>","",w.deck_tag(ch)).strip(); wtag=lambda x:re.sub("<[^>]+>","",w.word_tag(x)).strip()
def study(x): x.type=2; x.queue=2; x.ivl=5; c.update_card(x)
assert mine("龘")==[("RTKTEST::Words",False,"",2,0),("RTKTEST::Single",True,"龘",1,0)],mine("龘"); assert tag("龘")=="" and wtag("龘龘")==""
study(k); assert tag("龘")=="kanji" and wtag("龘")==""  # studied, but not as a word
study(a); assert tag("龘")=="studied" and wtag("龘龘")=="studied" and wtag("龘x")=="" and ' have"' in w.deck_tag("龘"),"must show without reading the decks again"
h.reps=9; c.update_card(h); assert tag("𪚥")==""  # reset to new after old reviews
study(h); assert tag("𪚥")=="kanji"; cfg["kanji_decks"]=[]; assert tag("𪚥")=="studied"==wtag("𪚥")
cfg["kanji_decks"]=[str(c.decks.id("RTKTEST"))]; assert tag("𪚥")==tag("龘")=="kanji" and wtag("龘龘")==""; cfg["kanji_decks"]=K  # decks inside a marked one
study(add("齉齉(する)",did)); w.read_decks.cache_clear(); assert wtag("齉齉")==wtag("齉齉(する)")=="studied"
cfg["kanji_decks_only"]=True; assert tag("龘")=="studied" and tag("𪚥")=="studied" and tag("齉")=="" and wtag("齉齉")=="studied"; o=m.panel("齉齉",True,{**m.DEFAULTS,"word_tags":True,"kanji_tags":True}); assert o.count(">studied<")==1 and o.index(">studied<")<o.index('class="e"'); cfg["kanji_decks_only"]=False; assert tag("齉")=="studied"
assert w.in_decks("龗")==[] and w.deck_tag("龗")=="" and not w.in_decks("x") and "Not in" in w.decks_html("龗")
h_=w.decks_html("龘"); assert ">Words</button>" in h_ and "2 words, 1 studied" in h_ and ">Single</button>" in h_; c.decks.rename(kid,"RTKTEST::All in one Kanji"); assert ">All in o…</button>" in w.decks_html("龘")
opened=[]; w.dialogs=type("X",(),{"open":staticmethod(lambda *x,**y:opened.append((x[0],y)))}); w.show_cards(*re.findall(r'data-do="cards:([^"]+)"',h_)[0].split("&#9;")); assert opened[0][0]=="Browser" and set(c.find_cards(opened[0][1]["search"][0]))=={a.id,b.id}
add("手",did); z=add("手",kid); w.read_decks.cache_clear(); assert mine("扌")==[("RTKTEST::All in one Kanji",True,"手",1,0)] and len(mine("手"))==2
cfg["kanji_decks"]=None; print("marked by field:",[name(int(d)) for d in w.marked_decks()])
for bad in ("x",5,{}): cfg["kanji_decks"]=bad; assert m.settings()["kanji_decks"] is None
cfg["kanji_decks"]=None
D=m.DEFAULTS; ON={**D,"word_tags":True,"kanji_tags":True}; text=lambda h:re.sub("<[^>]+>"," ",h); on,off=m.panel("齉齉",True,ON),m.panel("齉齉",True,D); assert on.count(">studied<")==2 and ">studied<" not in off and not m.settings()["word_tags"],text(on)
assert m.panel("持",True,ON).count("in a kanji deck")+m.panel("持",True,ON).count(">studied<")<=2  # no tags on parts
wo,ka=m.panel("齉齉",True,{**D,"word_tags":True}),m.panel("齉齉",True,{**D,"kanji_tags":True}); at=lambda h:[h.index(">studied<")<h.index('class="e"')] if h.count(">studied<")==1 else None; assert at(wo)==[True] and at(ka)==[False]
for old,want in (({"deck_tags":True},(True,True)),({"deck_tags":True,"word_tags":False,"kanji_tags":True},(False,True)),({"deck_tags":False},(False,False)),({},(False,False))): k0=dict(cfg); cfg.clear(); cfg.update(old); assert (m.settings()["word_tags"],m.settings()["kanji_tags"])==want,old; cfg.clear(); cfg.update(k0)
ix=s.Index(); assert "In your decks:" in ix.html("勝") and "Not in your decks" in ix.html("龗") or print("龗:",re.sub("<[^>]+>"," ",ix.html("龗"))[:200])
cfg["word_tags"]=cfg["kanji_tags"]=True; h=ix.html("齉"); assert h.count(">studied<")==2,text(h); cfg["word_tags"]=cfg["kanji_tags"]=False; assert ">studied<" not in ix.html("齉"); cfg["word_tags"]=cfg["kanji_tags"]=True
cfg["kanji_decks_only"]=True; print("成功, only kanji decks:",text(m.panel("成功",True,ON))[:70],"| 成",repr(tag("成")),"功",repr(tag("功")),"word",wtag("成功")); cfg["kanji_decks_only"]=False
for ch in "勝人扌亻𠂉龹解": print(ch,"|",re.sub("<[^>]+>"," ",w.decks_html(ch)),"|",tag(ch))
t=time.time(); m.panel("説明",True,{**D,"word_tags":True,"kanji_tags":True}); print("panel ms with",int(1000*(time.time()-t))); t=time.time(); m.panel("説明",True,D); print("without",int(1000*(time.time()-t)))
T='<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'
open(sys.argv[5],"w").write(T+m.STYLE+m.panel("勝つ",True,{**D,"word_tags":True,"kanji_tags":True,"part_frequency":True}))
open(sys.argv[5].replace(".html","-search.html"),"w").write(T+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(ix.html("持")).replace("</","<\\/")+",15)</script>")
mw.col.close(); print("PASS decks")
