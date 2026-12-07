# Every shape without a character shows its drawing: in the panel, in dev mode, as a heading and in the search chips
import sys
P,B,O=sys.argv[1:4]; sys.path[:0]=[P,B+"/addons21"]; sys.dont_write_bytecode=True
import anki.lang, aqt; anki.lang.set_lang("en")
class MW: pass
aqt.mw=MW(); import rtk_overlay as m, rtk_overlay.search as s
from xml.dom.minidom import parseString
used={n[0] for _,_,ps in m.RTK.values() for g,n in ps if not g}
assert m.SHAPES.keys()<=used,m.SHAPES.keys()-used
for name,svg in m.SHAPES.items():
    parseString(svg); k=next(k for k,v in m.RTK.items() if m.KANJI.fullmatch(k) and any(not g and n[0]==name for g,n in v[2]))
    for dev in (False,True): assert svg in m.panel(k,True,{**m.DEFAULTS,"dev_mode":dev,"similar":False}),(name,k,dev)
    assert svg in m.section(name,{**m.DEFAULTS,"similar":False})
class IX: word_count={}; names={}
assert m.SHAPES["mist"] in s.Index.chips(IX,["mist"]) and ">木<" in s.Index.chips(IX,["木"])
m.EDITS["mist"]={"symbol":"龺"}; assert m.icon("mist")=="龺"; m.EDITS.clear()
open(O,"w").write('<!doctype html><meta charset=utf8><body class=nightMode style="background:#222;color:#eee;font-family:sans-serif">'+m.STYLE+"<style>#rtk{position:static!important;max-height:none!important;width:430px!important;display:inline-block;vertical-align:top;margin:6px}</style>"+"".join(m.panel(k,True,{**m.DEFAULTS,"stories":0,"similar":False}) for k in "朝観愛寒索")); print("PASS shapes, still without one:",sorted(used-m.SHAPES.keys()))
