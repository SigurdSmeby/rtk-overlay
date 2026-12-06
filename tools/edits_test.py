# Run against the test copy only: it writes and removes user_files/my_edits.json
import sys,importlib,json
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
assert "/scratchpad/" in m.__file__ and not m.EDITS_FILE.exists()
D=m.DEFAULTS; P_=lambda k,**c:m.panel(k,True,{**D,**c}); parts=lambda k:[g or n[0] for g,n,_ in m.tree(k)]
base=json.dumps(m.RTK,sort_keys=True)
try:
    for k in m.RTK:  # what the edit window shows must read back as the same parts
        old=[[g,[x for x in n if x[0]!="×"] and n or n] for g,n in m.RTK[k][2]]; t=m.parts_text(k); m.set_parts(k,t)
        assert m.parts_text(k)==t,(k,t)
    m.load_data(); assert json.dumps(m.RTK,sort_keys=True)==base
    m.save_edit("角",{"parts":"⺈ 月","story":"MINE"}); assert parts("角")==["⺈","月"]
    sub=next(n for n in m.tree("解") if n[0]=="角"); assert [x[0] for x in sub[2]]==["⺈","月"]
    assert m.RTK["角"][1][0]=="MINE" and "MINE" in P_("角",stories=0).split("<details class")[0] and P_("角",stories=4).count('<div class="s own">MINE</div><div class="s">')==1
    m.save_edit("亻",{"story":"FORM"}); assert "FORM" in P_("何")
    m=importlib.reload(m); assert m.EDITS["角"]["parts"]=="⺈ 月" and m.RTK["角"][1][0]=="MINE"; print("survives restart")
    m.save_edit("角",{}); m.save_edit("亻",{}); assert json.dumps(m.RTK,sort_keys=True)==base; print("reset gives the original")
    m.EDITS_FILE.write_text("{broken"); m=importlib.reload(m); assert not m.EDITS and not m.EDITS_FILE.exists() and m.EDITS_FILE.with_suffix(".broken.json").read_text()=="{broken"; print("damaged file kept aside")
    assert "Other forms" in P_("人") and "Other forms" not in P_("人",other_forms=False)
    assert "mix up" in P_("悩") and "mix up" not in P_("悩",similar=False)
    cfg={"other_forms":False,"similar":False}; mw.addonManager.getConfig=lambda n:cfg; assert not m.settings()["similar"] and not m.settings()["other_forms"]
    print("PASS edits")
finally:
    for f in m.EDITS_FILE.parent.glob("my_edits*"): f.unlink()
open(sys.argv[5],"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+(m.EDITS.update({"待":{"story":"I WAIT in LINE at the Buddhist TEMPLE. The line never moves."}}) or m.load_data() or P_("待")))
mw.col.close()
