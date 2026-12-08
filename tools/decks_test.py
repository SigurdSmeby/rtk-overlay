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
assert w.in_decks("龗")==[] and w.deck_tag("龗")=="" and not w.in_decks("x") and w.kanji_links("龗")==""
h_=w.kanji_links("龘"); assert ">Single</button>" in h_ and "Words" not in h_ and h_.count("<button")==1; c.decks.rename(kid,"RTKTEST::All in one Kanji"); assert ">All in o…</button>" in w.kanji_links("龘")
two=c.decks.id("RTKTEST::Two"); e2=add("龘龘",two); w.read_decks.cache_clear(); l=w.word_links("龘龘"); assert re.findall(">([^<]+)</button>",l)==["Two","Words"] and wtag("龘龘")=="studied"  # one word in two decks
opened=[]; w.dialogs=type("X",(),{"open":staticmethod(lambda *x,**y:opened.append((x[0],y)))})
for x in re.findall(r'data-do="cards:([^"]+)"',l): w.show_cards(*x.split("&#9;"))
assert [list(c.find_cards(o[1]["search"][0])) for o in opened]==[[e2.id],[a.id]] and opened[0][0]=="Browser"; assert not w.word_links("𪚥") and not w.word_links("nothing")
add("手",did); z=add("手",kid); w.read_decks.cache_clear(); assert mine("扌")==[("RTKTEST::All in one Kanji",True,"手",1,0)] and len(mine("手"))==2
cfg["kanji_decks"]=None; print("marked by field:",[name(int(d)) for d in w.marked_decks()])
for bad in ("x",5,{}): cfg["kanji_decks"]=bad; assert m.settings()["kanji_decks"] is None
cfg["kanji_decks"]=None
D=m.DEFAULTS; ON={**D,"word_tags":True,"kanji_tags":True}; text=lambda h:re.sub("<[^>]+>"," ",h); on,off=m.panel("齉齉",True,ON),m.panel("齉齉",True,D); assert on.count(">studied<")==2 and ">studied<" not in off and not m.settings()["word_tags"],text(on)
assert m.panel("持",True,ON).count("in a kanji deck")+m.panel("持",True,ON).count(">studied<")<=2  # no tags on parts
wo,ka=m.panel("齉齉",True,{**D,"word_tags":True}),m.panel("齉齉",True,{**D,"kanji_tags":True}); at=lambda h:[h.index(">studied<")<h.index('class="e"')] if h.count(">studied<")==1 else None; assert at(wo)==[True] and at(ka)==[False]
for old,want in (({"deck_tags":True},(True,True)),({"deck_tags":True,"word_tags":False,"kanji_tags":True},(False,True)),({"deck_tags":False},(False,False)),({},(False,False))): k0=dict(cfg); cfg.clear(); cfg.update(old); assert (m.settings()["word_tags"],m.settings()["kanji_tags"])==want,old; cfg.clear(); cfg.update(k0)
ix=s.Index(); cfg["kanji_decks"]=K; h=ix.html("龘"); i=h.index(">All in o…</button>"); assert h.count(">All in o…</button>")==1 and i<h.index("Your words with") and "Kanji decks:" not in h and "Not in your" not in ix.html("龗")  # behind the kanji itself
assert ">All in o…</button>" not in m.panel("龘",True,ON) and ix.html("扌").count(">All in o…</button>")==1  # only in the search; 扌 is on the card for 手
add("龘々",kid); w.read_decks.cache_clear(); assert w.kanji_links("龘").count("<button")==1; cfg["kanji_decks"]=None  # one link for each deck
cfg["word_tags"]=cfg["kanji_tags"]=True; h=ix.html("齉"); assert h.count(">studied<")==2,text(h); cfg["word_tags"]=cfg["kanji_tags"]=False; assert ">studied<" not in ix.html("齉"); cfg["word_tags"]=cfg["kanji_tags"]=True
cfg["kanji_decks_only"]=True; print("成功, only kanji decks:",text(m.panel("成功",True,ON))[:70],"| 成",repr(tag("成")),"功",repr(tag("功")),"word",wtag("成功")); cfg["kanji_decks_only"]=False
t=time.time(); ix.html("人"); print("search 人 ms",int(1000*(time.time()-t))); h=ix.html("龘"); assert h.count(">Words</button>")==2 and h.count(">Two</button>")==1,text(h)
count=lambda h:dict(re.findall(r"<summary>([^(<]+) \((\d+)\)",h))
for only in (False,True):  # the lists and the tags must agree
    cfg["kanji_decks_only"]=only; cs,ws=w.all_studied()
    for x in {*m.RTK,*m.RADICALS,*cs}: assert bool(cs.get(x))==bool(w.deck_tag(x)),(only,x,cs.get(x),w.deck_tag(x))
    for x in ix.words: assert bool(ws[x])==bool(w.word_tag(x)),x
    for q in ("@kanji","@radical","@part","@word","@studied","@new","@kanji @studied","@radical @studied","@radical @new","@studied @new","@studied 寺","@new water","@word @studied 人"):
        t=time.time(); h=ix.html(q); print(only,q,count(h),int(1000*(time.time()-t)),"ms",len(h)//1000,"kB")
cfg["kanji_decks_only"]=False
assert ix.html("@rad")==ix.html("@radicals")==ix.html("＠RADICAL")==ix.html("@radical") and count(ix.html("@radical"))=={"Radicals":"300"}
assert ix.html("@")==ix.html("@zzz")==ix.html("@kanji @zzz")==s.TAG_HELP and "Nothing found" in ix.html("@kanji qqqq") and "<b>" not in ix.html("@kanji <b>")
assert "find:持" in ix.html("@kanji 寺") and "find:持" in ix.html("@kanji hold") and count(ix.html("@kanji hold")).keys()=={"Kanji"}
for n,q in (("tag1","@studied"),("tag2","@radical"),("tag3","")): open(sys.argv[5].replace("decks",n),"w").write('<!doctype html><meta charset=utf8><body class="nightMode night_mode" style="font-family:sans-serif">'+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(ix.html(q)).replace("</","<\\/")+",15)</script>")
for ch in "勝人扌亻𠂉龹解": print(ch,"|",re.sub("<[^>]+>"," ",w.kanji_links(ch)),"|",tag(ch))
t=time.time(); m.panel("説明",True,{**D,"word_tags":True,"kanji_tags":True}); print("panel ms with",int(1000*(time.time()-t))); t=time.time(); m.panel("説明",True,D); print("without",int(1000*(time.time()-t)))
T='<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'
open(sys.argv[5],"w").write(T+m.STYLE+m.panel("勝つ",True,{**D,"word_tags":True,"kanji_tags":True,"part_frequency":True}))
open(sys.argv[5].replace(".html","-search.html"),"w").write(T+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(ix.html("様")).replace("</","<\\/")+",15)</script>")
mw.col.close(); print("PASS decks")
