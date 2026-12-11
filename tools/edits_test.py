# Run against the test copy only: it writes and removes user_files/my_edits.json
import sys,importlib,json
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
assert "/scratchpad/" in m.__file__ and not m.EDITS_FILE.exists() and not m.STORIES_FILE.exists()
D=m.DEFAULTS; P_=lambda k,**c:m.panel(k,True,{**D,**c}); parts=lambda k:[g or n[0] for g,n,_ in m.tree(k)]
# defaults.json: loaded, not written to your file, and the fallback for back to original
assert m.EDITS["口"]=={"shades":{"opening":"gray"}} and m.row_names("口",["mouth"])==(["mouth"],["opening"]) and m.changed()==[]
m.save_edit("口",{"shades":{}}); assert m.changed()==["口"] and m.EDITS_FILE.exists(); m.save_edit("口",{}); assert m.EDITS["口"]==m.BASE["口"] and json.loads(m.EDITS_FILE.read_text())=={}
m.EDITS_FILE.unlink(); m.STORIES_FILE.unlink(); print("defaults")
m.BASE.clear(); m.EDITS.clear(); m.read_edits(); m.load_data()  # the checks below were written for no defaults
def fresh():  # a restart, still without defaults
    r=importlib.reload(m); r.BASE.clear(); r.EDITS.clear(); r.read_edits(); r.load_data(); return r
base=json.dumps(m.RTK,sort_keys=True)
try:
    for k in m.RTK:  # what the edit window shows must read back as the same parts
        old=[[g,[x for x in n if x[0]!="×"] and n or n] for g,n in m.RTK[k][2]]; t=m.parts_text(k); m.set_parts(k,t)
        assert m.parts_text(k)==t,(k,t)
    m.load_data(); assert json.dumps(m.RTK,sort_keys=True)==base
    m.save_edit("角",{"parts":"⺈ 月","story":"MINE"}); assert parts("角")==["⺈","月"]
    sub=next(n for n in m.tree("解") if n[0]=="角"); assert [x[0] for x in sub[2]]==["⺈","月"]
    assert m.RTK["角"][1][0]=="MINE" and "MINE" in P_("角",stories=0).split("<details class")[0] and P_("角",stories=4).count('<div class="s own">MINE</div><div class="s"')==1
    m.save_edit("亻",{"story":"FORM"}); assert "FORM" in P_("何")
    m=fresh(); assert m.EDITS["角"]["parts"]=="⺈ 月" and m.RTK["角"][1][0]=="MINE"; print("survives restart")
    m.save_edit("角",{}); m.save_edit("亻",{}); assert json.dumps(m.RTK,sort_keys=True)==base; print("reset gives the original")
    m.refresh=lambda:None
    def red(k,c): return {x.lower() for x in re.findall(f'<mark class="{c}"[^>]*>(.*?)</mark>',m.story_html(m.RTK[k][1],k))}
    assert "enticed" in red("誘","main") and {"excel","excels","words"}<=red("誘","part") and {"spidey","threads"}<=red("線","part")
    assert m.row_names("言",["say","words","keitai","Socrates"])==(["speech","Socrates"],["say","words","keitai"]),m.row_names("言",["say","words","keitai","Socrates"])
    assert m.row_names("糸",["thread","spiderman","Spidey","Venom"])==(["thread","spiderman"],["string","Spidey","Venom"]) and m.row_names("口",["mouth"])==(["mouth","opening"],[])
    rn=lambda:m.row_names("言",["say","words","keitai","Socrates"])
    m.move_name("言","words","gray"); assert rn()==(["speech","Socrates","words"],["say","keitai"]); m.move_name("言","words","white"); assert "words" in rn()[1]
    m.set_shade("言","talking","white","new"); m.move_name("言","speech","white"); assert rn()[0]==["Socrates","talking"] and "speech" in rn()[1],rn()
    assert "talking" in m.names_of("言") and "talking" in m.color_pattern("誘").pattern and "talking" in P_("誘"); m.save_edit("言",{}); assert rn()[0]==["speech","Socrates"]
    m.save_edit("言",{"names":["a","b","c"],"white":2}); assert m.row_names("言",["say"])==(["a","b"],["c"]); m.save_edit("言",{})
    for want in ("main","part"): m.next_color("誘","Talker"); assert "talker" in red("誘",want),want
    m.next_color("誘","talker"); assert not any("talker" in red("誘",c) for c in ("main","part"))
    m.next_color("誘","enticed"); assert "enticed" in red("誘","part"); m.save_edit("誘",{}); assert "enticed" in red("誘","main")
    m.save_edit("言",{"symbol":"a","story":"KEEP"}); m.save_edit("禾",{"parts":"木"}); m.save_edit("人",{"story":"S"}); assert set(m.changed())=={"言","禾"}
    assert "Revert all changes (2)" in P_("誘",dev_mode=True) and P_("誘",dev_mode=True).count('"revert:')==2 and "evert" not in P_("誘")
    m.revert("言"); assert m.EDITS["言"]=={"story":"KEEP"} and m.symbol("言")=="言"
    m.askUser=lambda *a,**k:False; m.revert_all(); assert "禾" in m.EDITS
    m.askUser=lambda *a,**k:True; m.revert_all(); assert m.EDITS=={"言":{"story":"KEEP"},"人":{"story":"S"}} and parts("禾")==["丿","木"]; m.save_edit("言",{}); m.save_edit("人",{}); assert json.dumps(m.RTK,sort_keys=True)==base; print("revert")
    on,off,no=P_("誘",dev_mode=True),P_("誘",dev_mode=True,dev_view=False),P_("誘"); assert "dev: on" in on and "newname:" in on and "dev: off" in off and "newname:" not in off and "devview" not in no and off.replace(off[off.index("<summary>RTK")+12:off.index("</summary>")],"",1)==no; print("dev view")
    real,m.refresh=m.refresh,lambda *a,**k:None; st=lambda:m.RTK["誘"][1]; a,b,c,d=list(st())[:4]
    m.toggle_favorite("誘",c); m.toggle_favorite("誘",d); assert st()[:4]==[d,c,a,b] and len(st())==len(set(st()))
    m.save_edit("誘",m.EDITS["誘"]|{"story":"MINE","parts":"言"}); assert st()[:5]==["MINE",d,c,a,b] and m.pinned("誘")==3 and P_("誘",stories=0).split('class="more"')[0].count('<div class="s')>=3
    assert P_("誘").count('class="s fav"')==2 and "★" not in P_("誘") and P_("誘",dev_mode=True).count("★")==2 and m.changed()==["誘"]
    m.revert("誘"); assert m.EDITS["誘"]=={"story":"MINE","favorites":[d,c]} and not m.changed(); m.toggle_favorite("誘",d); m.toggle_favorite("誘",c); assert m.EDITS=={"誘":{"story":"MINE"}} and st()[1:3]==[a,b]
    m.save_edit("誘",{}); m.refresh=real; assert json.dumps(m.RTK,sort_keys=True)==base; print("favorites")
    none,one,all_=(P_("誘",levels=n) for n in (-1,1,0)); tree_=none.split('<div class="all" hidden>'); assert len(tree_)==2 and "秀" not in tree_[0] and 'class="t"' not in tree_[0] and "class=t" in tree_[1] and none.count("+ parts")==1 and 'class="all"' not in one+all_ and "+ parts" not in all_
    assert "+ parts" not in P_("一",levels=-1); old=mw.addonManager.getConfig  # nothing to open
    for n,want in ((-1,-1),(0,0),(6,6),(-2,0),(7,0)): mw.addonManager.getConfig=lambda x:{"levels":n}; assert m.settings()["levels"]==want
    mw.addonManager.getConfig=old; n=len(m.RTK["誘"][1]); assert n>4 and "More stories" not in P_("誘",stories=-1) and P_("誘",stories=-1).count('<div class="s"')==P_("誘",stories=4).count('<div class="s"') and "More stories" in P_("誘",stories=4); print("levels")
    for k in m.RTK:  # coloring never changes the text itself, also in dev mode
        for st in m.RTK[k][1]:
            for dev in (False,True): assert re.sub("<[^>]+>","",m.story_html([st],k,dev=dev))==m.escape(st)+"☆"*dev,(k,st)
    m.save_edit("key",{"symbol":"ユ"}); assert ">ユ</button>" in P_("候") and m.parts_text("候")=="亻 丨 key 矢"; m.save_edit("key",{}); print("colors and symbols")
    assert not m.LOG_FILE.exists(); mw.addonManager.getConfig=lambda n:{"dev_mode":True}; m.save_edit("禾",{"parts":"ハ 木"},"replace 丿 with ハ"); line=json.loads(m.LOG_FILE.read_text()); assert line["parts"]=={"before":"丿 木","after":"ハ 木"}; m.save_edit("禾",{}); m.LOG_FILE.unlink(); mw.addonManager.getConfig=lambda n:{}; print("log only in dev mode")
    m.EDITS_FILE.write_text("{broken"); m=fresh(); assert not m.EDITS and not m.EDITS_FILE.exists() and m.EDITS_FILE.with_suffix(".broken.json").read_text()=="{broken"; print("damaged file kept aside")
    read=lambda f:json.loads(f.read_text()); old={"角":{"story":"MINE","parts":"⺈ 月"},"誘":{"favorites":["X"]}}; m.EDITS_FILE.write_text(json.dumps(old)); m=fresh()
    for _ in range(2): assert m.EDITS==old and read(m.EDITS_FILE)=={"角":{"parts":"⺈ 月"}} and read(m.STORIES_FILE)=={"角":{"story":"MINE"},"誘":{"favorites":["X"]}}; m=fresh()
    mw.addonManager.getConfig=lambda n:{"dev_mode":True}; m.save_edit("誘",{"story":"SECRET"}); assert not m.LOG_FILE.exists(); mw.addonManager.getConfig=lambda n:{}
    m.save_edit("誘",{}); m.save_edit("角",{}); assert read(m.STORIES_FILE)==read(m.EDITS_FILE)=={}; print("stories and favorites in their own file, never logged")
    assert "Other forms" in P_("人") and "Other forms" not in P_("人",other_forms=False)
    assert "mix up" in P_("悩") and "mix up" not in P_("悩",similar=False)
    cfg={"other_forms":False,"similar":False}; mw.addonManager.getConfig=lambda n:cfg; assert not m.settings()["similar"] and not m.settings()["other_forms"]
    print("PASS edits")
finally:
    for f in m.EDITS_FILE.parent.glob("my_*"): f.unlink()
open(sys.argv[5],"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+(m.EDITS.update({"待":{"story":"I WAIT in LINE at the Buddhist TEMPLE. The line never moves."}}) or m.load_data() or P_("待")))
mw.col.close()
