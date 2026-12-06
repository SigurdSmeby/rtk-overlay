import sys,json
src=open(sys.argv[4]).read(); sys.argv=sys.argv[:4]+sys.argv[5:]
pre=src[:src.index("sub=collections")]; exec(pre)
out=sys.argv[4]
m.apply_fixes("忘 = 亡 心\n# x\nbad line\n林 = 木×2"); t=m.find_parts("林",notes["林"],R)[0]; assert t[0][0]=="木" and "×2" in t[0][1]
def strokes(i,kids):
    c=cnt(i)
    if c: return c
    v=[mul(n) for n in kids]; return sum(v) if v and all(v) else None
def mul(n):
    x=strokes(n[0] or n[1][0],n[2]); return x and x*int(next((q[1:] for q in n[1] if q[0]=="×"),1))
order=sorted(word,key=lambda k:int(re.sub(r"\D","",notes[k]["RTK Index (new)"]) or 9999) if k in notes else 99999)
# your Manabi kanji, then the parts inside them, then every other part and RTK kanji
inside=collections.Counter()
def walk(t):
    for g,names,kids in t: inside[g or names[0]]+=1; walk(kids)
for k in order: walk(m.tree(k))
mine=set(order)|set(inside); parts=set(m.PART_NAMES)
order+=[p for p,_ in inside.most_common() if p not in word]; seen=set(order)
order+=[k for k in [*m.PART_NAMES,*m.RTK] if not (k in seen or seen.add(k))]
cards=[];sus=0
for k in order:
    n=notes.get(k); t,r=m.find_parts(k,n,R); bad=False
    def chk(i,kids):
        global bad
        if not kids or i=="車": return False  # 十田十 share one long stroke
        v=[mul(q) for q in kids]; c=cnt(i)
        return bool(c and all(v) and abs(sum(v)-c)>1) or any(chk(q[0] or q[1][0],q[2]) for q in kids)
    bad=chk(k,t); sus+=bad
    names=m.names_of(k,n,R) or ["no name"]; kw=names[0]; e=m.escape
    also=f' <span class="n">· {e(", ".join(names[1:]))}</span>' if names[1:] else ""
    group=("m" if k in mine else "")+("p" if k in parts else "")
    cards.append(f'<article data-k="{e(k)}" data-g="{group}" data-s="{e((k+" "+" ".join(names)).lower())}" class="{"sus" if bad else ""}"><label><input type="checkbox"> wrong</label><span class="k">{k if len(k)==1 else ""}</span><span class="kw">{e(kw)}</span>{also}{"".join(m.part_html(p,R,r) for p in t)}{m.filed_under(t,r,R)}</article>')
css=m.STYLE.replace("<style>","").replace("</style>","").replace("#rtk{position:fixed;","#none{").replace("#rtk ","article ")
open(out,"w").write(f'''<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>RTK parts review</title><style>{css}
:root{{color-scheme:light dark}}body{{font:15px/1.45 sans-serif;margin:0}}header{{position:sticky;top:0;background:Canvas;padding:12px 16px;border-bottom:1px solid #8886;display:flex;gap:14px;flex-wrap:wrap;align-items:center;z-index:2}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;padding:16px}}article{{border:1px solid #8886;border-radius:8px;padding:10px 14px;content-visibility:auto;contain-intrinsic-size:270px 200px}}article.sus{{border-color:#d08a20}}article label{{float:right;font-size:13px}}article:has(:checked){{outline:2px solid #c0392b}}article[hidden]{{display:none}}input[type=search]{{font:inherit;padding:4px 8px}}</style>
<header><b>{len(order)} kanji and parts</b><select id="g" aria-label="Show"><option value="">Everything</option><option value="m">My Manabi kanji and their parts ({len(mine)})</option><option value="p">Only parts ({len(parts)})</option></select><input type="search" id="q" aria-label="Search" placeholder="kanji, part or name"><label><input type="checkbox" id="s"> only suspicious ({sus})</label><label><input type="checkbox" id="w"> only marked wrong</label><button id="c">Copy marked kanji</button><span id="n" role="status"></span></header><main>{"".join(cards)}</main>
<script>const A=[...document.querySelectorAll("article")],$=i=>document.getElementById(i);let M=new Set(JSON.parse(localStorage.rtkWrong||"[]"));
const draw=()=>{{const q=$("q").value.trim().toLowerCase();for(const a of A)a.hidden=!(a.dataset.g.includes($("g").value)&&(!q||a.dataset.s.includes(q)||q.includes(a.dataset.k))&&(!$("s").checked||a.classList.contains("sus"))&&(!$("w").checked||M.has(a.dataset.k)));$("n").textContent=M.size+" marked"}};
for(const a of A){{const b=a.querySelector("input");b.checked=M.has(a.dataset.k);b.onchange=()=>{{M[b.checked?"add":"delete"](a.dataset.k);localStorage.rtkWrong=JSON.stringify([...M]);draw()}}}}
for(const i of["q","s","w","g"])$(i).oninput=draw;$("c").onclick=()=>prompt("Copy these:",[...M].join(" "));draw()</script></html>''')
print("cards",len(cards),"suspicious",sus); mw.col.close()
