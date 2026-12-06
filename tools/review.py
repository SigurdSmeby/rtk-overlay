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
cards=[];sus=0
for k in order:
    n=notes.get(k); t,r=m.find_parts(k,n,R); bad=False
    def chk(i,kids):
        global bad
        if not kids or i=="車": return False  # 十田十 share one long stroke
        v=[mul(q) for q in kids]; c=cnt(i)
        return bool(c and all(v) and abs(sum(v)-c)>1) or any(chk(q[0] or q[1][0],q[2]) for q in kids)
    bad=chk(k,t); sus+=bad
    kw=m.strip_html(n["Keyword"]) if n else m.RTK.get(k,[""])[0]
    cards.append(f'<article data-k="{k}" data-s="{k} {m.escape(kw.lower())}" class="{"sus" if bad else ""}"><label><input type="checkbox"> wrong</label><span class="k">{k}</span><span class="kw">{m.escape(kw)}</span>{"".join(m.part_html(p,R,r) for p in t)}{m.filed_under(t,r,R)}</article>')
css=m.STYLE.replace("<style>","").replace("</style>","").replace("#rtk{position:fixed;","#none{").replace("#rtk ","article ")
open(out,"w").write(f'''<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>RTK parts review</title><style>{css}
:root{{color-scheme:light dark}}body{{font:15px/1.45 sans-serif;margin:0}}header{{position:sticky;top:0;background:Canvas;padding:12px 16px;border-bottom:1px solid #8886;display:flex;gap:14px;flex-wrap:wrap;align-items:center;z-index:2}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;padding:16px}}article{{border:1px solid #8886;border-radius:8px;padding:10px 14px;content-visibility:auto;contain-intrinsic-size:270px 200px}}article.sus{{border-color:#d08a20}}article label{{float:right;font-size:13px}}article:has(:checked){{outline:2px solid #c0392b}}article[hidden]{{display:none}}input[type=search]{{font:inherit;padding:4px 8px}}</style>
<header><b>{len(order)} Manabi kanji</b><input type="search" id="q" aria-label="Search" placeholder="kanji or keyword"><label><input type="checkbox" id="s"> only suspicious ({sus})</label><label><input type="checkbox" id="w"> only marked wrong</label><button id="c">Copy marked kanji</button><span id="n" role="status"></span></header><main>{"".join(cards)}</main>
<script>const A=[...document.querySelectorAll("article")],$=i=>document.getElementById(i);let M=new Set(JSON.parse(localStorage.rtkWrong||"[]"));
const draw=()=>{{const q=$("q").value.trim().toLowerCase();for(const a of A)a.hidden=!((!q||a.dataset.s.includes(q)||q.includes(a.dataset.k))&&(!$("s").checked||a.classList.contains("sus"))&&(!$("w").checked||M.has(a.dataset.k)));$("n").textContent=M.size+" marked"}};
for(const a of A){{const b=a.querySelector("input");b.checked=M.has(a.dataset.k);b.onchange=()=>{{M[b.checked?"add":"delete"](a.dataset.k);localStorage.rtkWrong=JSON.stringify([...M]);draw()}}}}
for(const i of["q","s","w"])$(i).oninput=draw;$("c").onclick=()=>prompt("Copy these:",[...M].join(""));draw()</script></html>''')
print("cards",len(cards),"suspicious",sus); mw.col.close()
