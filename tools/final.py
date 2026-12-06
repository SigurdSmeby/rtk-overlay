import sys
src=open(sys.argv[4]).read(); exec(src[:src.index("sub=collections")])
def show(t,r=None): return " ".join((n[0] or n[1][0])+next((q for q in n[1] if q[0]=="×"),"")+("*" if n is r else "")+(f"({show(n[2],r)})" if n[2] else "") for n in t)
for k in "転謝亡合金恐穏暗未来状院帰感願体桃説験林森品弱朝建銀笑導留内年旅阪都寒世事": print(k,show(*m.find_parts(k,notes[k],R)))
g=lambda k:show(m.find_parts(k,None,R)[0])
for k,w in {"未":"木 一","状":"丬 犬(大 丶)","転":"車(十×2 田) 云(二 厶)","亡":"亠 𠃊","合":"亼(𠆢 一) 口","金":"𠆢 王 丷","林":"木×2","壬":"丿 士","白":"丿 日","玉":"王 丶","貝":"目 ハ","分":"八 刀","弟":"丷 弔(弓 丨) 丿","六":"亠 ハ","求":"亠 氺 丶","単":"⺍ 田 十","敷":"甫(一 用(月 丨) 丶) 方(亠 勹) 攵","恵":"十 田 心","候":"亻 丨 key 矢(丿 天(大 一))"}.items(): assert g(k)==w,(k,g(k))
assert "身(" in g("謝") and "丿" in g("謝")
blank={n[0] for k in word for n in m.tree(k) if not n[1] and n[0] not in R}; print("no name:","".join(blank))
def dep(t): return 1+max((dep(n[2]) for n in t),default=0) if t else 0
print("no parts:",len([k for k in word if not m.tree(k)]),"depth",collections.Counter(dep(m.tree(k)) for k in word))
import time; a=time.time(); [m.panel(k) for k in word]; print("ms",1000*(time.time()-a)/len(word))
open(sys.argv[5],"w").write('<meta charset=utf8><body class=nightMode style="background:#222;color:#eee">'+m.STYLE+m.panel("笑留")); mw.col.close(); print("PASS")
