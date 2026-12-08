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
K=[str(kid)]; cfg["kanji_decks"]=K; green=lambda ch:' have"' in w.deck_tag(ch,True)
assert mine("龘")==[("RTKTEST::Words",False,"",2,0),("RTKTEST::Single",True,"龘",1,0)],mine("龘"); assert ">new<" in w.deck_tag("龘",True) and green("龘") and "my words, new" in w.deck_tag("龘")
k.type=2; k.queue=2; k.ivl=5; c.update_card(k); assert ">new<" in w.deck_tag("龘",True) and green("龘")  # studied, but not as a word
a.type=2; a.queue=2; a.ivl=5; a.reps=0; c.update_card(a); assert mine("龘")[0][4]==1 and ">✓<" in w.deck_tag("龘",True) and "✓ my words" in w.deck_tag("龘"),"must show without reading the decks again"
h.reps=9; c.update_card(h); assert ">new<" in w.deck_tag("𪚥",True) and not green("𪚥") and "kanji deck, new" in w.deck_tag("𪚥")  # reset to new after old reviews
h.type=2; h.queue=2; h.ivl=5; c.update_card(h); assert ">✓<" in w.deck_tag("𪚥",True) and not green("𪚥"); cfg["kanji_decks"]=[]; assert green("𪚥")
cfg["kanji_decks"]=[str(c.decks.id("RTKTEST"))]; assert not green("𪚥") and not green("龘"); cfg["kanji_decks"]=K  # decks inside a marked one
assert w.in_decks("龗")==[] and w.deck_tag("龗")=="" and not w.in_decks("x") and "Not in" in w.decks_html("龗")
h_=w.decks_html("龘"); assert ">Words</button>" in h_ and "2 words, 1 studied" in h_ and ">Single</button>" in h_; c.decks.rename(kid,"RTKTEST::All in one Kanji"); assert ">All in o…</button>" in w.decks_html("龘")
opened=[]; w.dialogs=type("X",(),{"open":staticmethod(lambda *x,**y:opened.append((x[0],y)))}); w.show_cards(*re.findall(r'data-do="cards:([^"]+)"',h_)[0].split("&#9;")); assert opened[0][0]=="Browser" and set(c.find_cards(opened[0][1]["search"][0]))=={a.id,b.id}
add("手",did); z=add("手",kid); w.read_decks.cache_clear(); assert mine("扌")==[("RTKTEST::All in one Kanji",True,"手",1,0)] and len(mine("手"))==2
cfg["kanji_decks"]=None; print("marked by field:",[name(int(d)) for d in w.marked_decks()])
for bad in ("x",5,{}): cfg["kanji_decks"]=bad; assert m.settings()["kanji_decks"] is None
cfg["kanji_decks"]=None
D=m.DEFAULTS; on=m.panel("勝",True,{**D,"deck_tags":True}); off=m.panel("勝",True,D); assert ' have"' in on or ">new<" in on; assert "my words" not in off and not m.settings()["deck_tags"]
ix=s.Index(); assert "In your decks:" in ix.html("勝") and "Not in your decks" in ix.html("龗") or print("龗:",re.sub("<[^>]+>"," ",ix.html("龗"))[:200])
for ch in "勝人扌亻𠂉龹解": print(ch,"|",re.sub("<[^>]+>"," ",w.decks_html(ch)),"|",re.sub("<[^>]+>","",w.deck_tag(ch)),green(ch))
t=time.time(); m.panel("説明",True,{**D,"deck_tags":True}); print("panel ms with",int(1000*(time.time()-t))); t=time.time(); m.panel("説明",True,D); print("without",int(1000*(time.time()-t)))
T='<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'
open(sys.argv[5],"w").write(T+m.STYLE+m.panel("勝つ",True,{**D,"deck_tags":True,"part_frequency":True}))
open(sys.argv[5].replace(".html","-search.html"),"w").write(T+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(ix.html("持")).replace("</","<\\/")+",15)</script>")
mw.col.close(); print("PASS decks")
