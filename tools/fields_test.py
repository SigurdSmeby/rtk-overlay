import sys
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
c=mw.col; cfg={}
class AM:
    def getConfig(s,n): return cfg
class PM: profile={}
mw.addonManager=AM(); mw.pm=PM(); import rtk_overlay.search as s
def state(q,kind):
    k=c.get_card(c.find_cards(q)[0]); h=m.on_card_will_show("",k,kind); return "none" if not h else "open" if " open onmouse" in h else "closed"
K='"note:%s" Kanji:糸'%"Kanji - Heisig order (new edition)"; R_='"note:%s" Radical:水'%"Kanji Radical English"; W="note:Manabi Word:解く"
both=lambda q:(state(q,"reviewQuestion"),state(q,"reviewAnswer"))
assert both(W)==("open","open") and both(K)==("closed","open"),(both(W),both(K))
assert both(R_)==("none","none"),both(R_)
d=c.get_card(c.find_cards(R_)[0]); cfg["fields"]={str(d.odid or d.did):"Radical"}; assert both(R_)==("closed","open")
ix=s.Index(); assert len(ix.words)>2700 and "糸" in ix.words and "亻" not in ix.words; print("words",len(ix.words))
cfg["fields"]={str(c.get_card(c.find_cards(W)[0]).did):""}; assert both(W)==("none","none")
c.close(); print("PASS auto")
