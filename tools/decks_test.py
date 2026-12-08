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
mine=lambda ch:[r for r in w.in_decks(ch) if r[0].startswith("RTKTEST")]
assert mine("龘")==[("RTKTEST::Single","龘",1,0),("RTKTEST::Words","",2,0)],mine("龘"); assert ">new<" in w.deck_tag("龘",True) and "in my decks, new" in w.deck_tag("龘")
a.type=2; a.queue=2; a.ivl=5; a.reps=0; c.update_card(a); assert mine("龘")[1]==("RTKTEST::Words","",2,1) and ">✓<" in w.deck_tag("龘",True),"must show without reading the decks again"
h.reps=9; c.update_card(h); assert ">new<" in w.deck_tag("𪚥",True)  # reset to new after old reviews
assert w.decks_text("龘")=="Single (not studied) · Words (2 words, 1 studied)" and w.in_decks("龗")==[] and w.deck_tag("龗")=="" and not w.in_decks("x")
D=m.DEFAULTS; on=m.panel("勝",True,{**D,"deck_tags":True}); off=m.panel("勝",True,D); assert ' have"' in on or ">new<" in on; assert "studied" not in off and not m.settings()["deck_tags"]
ix=s.Index(); assert "In your decks: " in ix.html("勝") and "Not in your decks" in ix.html("龗") or print("龗:",re.sub("<[^>]+>"," ",ix.html("龗"))[:200])
for ch in "勝人扌氵亻𠂉龹解": print(ch,"|",w.decks_text(ch))
t=time.time(); m.panel("説明",True,{**D,"deck_tags":True}); print("panel ms with",int(1000*(time.time()-t))); t=time.time(); m.panel("説明",True,D); print("without",int(1000*(time.time()-t)))
T='<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'
open(sys.argv[5],"w").write(T+m.STYLE+m.panel("勝つ",True,{**D,"deck_tags":True,"part_frequency":True}))
open(sys.argv[5].replace(".html","-search.html"),"w").write(T+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(ix.html("持")).replace("</","<\\/")+",15)</script>")
mw.col.close(); print("PASS decks")
