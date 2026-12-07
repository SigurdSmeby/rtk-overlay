import sys,json
src=open(sys.argv[4]).read(); sys.argv=sys.argv[:4]+sys.argv[5:]
pre=src[:src.index("sub=collections")]; exec(pre)
out=sys.argv[4]
m.apply_fixes("忘 = 亡 心\n# x\nbad line\n林 = 木×2"); t=m.find_parts("林")[0]; assert t[0][0]=="木" and "×2" in t[0][1]
times=lambda names:int(next((q[1:] for q in names if q[0]=="×"),1))
guess={}  # parts KanjiVG doesn't have: what is left of the kanji they are in, so the part is marked and not every kanji with it
def strokes(i,above=()):
    if cnt(i) or i in guess: return cnt(i) or guess[i]
    v=[] if i in above else [(strokes(g or n[0],(*above,i)) or 0)*times(n) for g,n in m.RTK.get(i,["",[],[]])[2]]
    return sum(v) if v and all(v) else None
for _ in range(3):  # a guess can make the next one possible
    left=collections.defaultdict(list)
    for k,v in m.RTK.items():
        for at,(g,n) in enumerate(v[2]):
            p=g or n[0]; rest=[(strokes(h or q[0]) or 0)*times(q) for b,(h,q) in enumerate(v[2]) if b!=at]
            if not cnt(p) and cnt(k) and all(rest) and times(n)==1 and cnt(k)>sum(rest): left[p].append(cnt(k)-sum(rest))
    guess={p:collections.Counter(x).most_common(1)[0][0] for p,x in left.items()}
VARIES=set("辶者牙及毎神奥离菫曽")  # printed with one stroke more in some kanji: 辶 has one dot or two
inner=lambda t:{g for g,_,_ in t}|{x for _,_,c in t for x in inner(c)}
FINE=set("車北巨島釜斎曷灘煉饗墟壺曾靄僅槿堇叟黑帶瀞櫛梟嚢卿熙厩顰")  # checked by hand: parts that share or lose strokes, or an old printed form
BASIC=set("鼎米而木曰鹵又十口一士瓦臼龍干牙二鼠月夕匕皿田目臣片日面馬舟了卜非入巴大己小刀土八由疋乙工爪父氏止斤長耳毛羽牛欠子門弓寸雨酉王山巾力竹火女人糸心手水西母川五凹凸兆乃甲円民兎亦乎亞爲齊几艸")  # one shape, so no parts
def suspicion(k):
    """Why the direct parts of k can't be right, or "". One stroke too many is fine: parts often share one."""
    kids=m.RTK.get(k,["",[],[]])[2]; v=[(strokes(g or n[0]) or 0)*times(n) for g,n in kids]; c=strokes(k)
    if not kids and len(k)==1 and m.RTK.get(k,[""])[0] and k not in BASIC: return "no parts"
    if not kids or not c or not all(v) or k in FINE or 0<=sum(v)-c<=1: return ""
    d=c-sum(v)
    if d==1 and VARIES&inner(m.tree(k)): return ""
    return f"{abs(d)} stroke{'s' if abs(d)>1 else ''} {'missing' if d>0 else 'too many'}: it has {c}, its parts {sum(v)}"
real=m.story_html; m.story_html=lambda stories,char,*a:f'<div data-st="{m.escape(char)}"></div>' if stories else ""  # filled in on a click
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
    t,r=m.find_parts(k); bad=suspicion(k); sus+=bool(bad)
    names=m.names_of(k) or [k if len(k)>1 else "no name"]; kw=names[0]; e=m.escape
    also=f' <span class="n">· {e(", ".join(names[1:]))}</span>' if names[1:] else ""
    group=("m" if k in mine else "")+("p" if k in parts else "")
    head=f'<span class="k">{m.icon(k)}</span><span class="kw">{e(kw)}</span>{also}'
    cards.append(f'<article data-k="{e(k)}" data-g="{group}" data-s="{e((k+" "+" ".join(names)).lower())}" class="{"sus" if bad else ""}"><label><input type="checkbox"> wrong</label>{f'<details><summary>{head}</summary>{m.story_html(st,k)}</details>' if (st:=m.RTK.get(k,["",[]])[1]) else f"<div>{head}</div>"}{bad and f'<p class="why">{bad}</p>'}{"".join(m.part_html(p,r) for p in t)}{m.filed_under(t,r)}</article>')
tales=json.dumps({k:re.sub(r' data-do="[^"]*" title="[^"]*"',"",real(v[1],k)) for k,v in m.RTK.items() if v[1]},ensure_ascii=False).replace("</","<\\/")
css=m.STYLE.replace("<style>","").replace("</style>","").replace("#rtk{position:fixed;","#none{").replace("#rtk ","article ")
open(out,"w").write(f'''<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>RTK parts review</title><style>{css}
:root{{color-scheme:light dark}}body{{font:15px/1.45 sans-serif;margin:0}}header{{position:sticky;top:0;background:Canvas;padding:12px 16px;border-bottom:1px solid #8886;display:flex;gap:14px;flex-wrap:wrap;align-items:center;z-index:2}}
main{{display:grid;align-items:start;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;padding:16px}}article{{--f:15px;border:1px solid #8886;border-radius:8px;padding:10px 14px;content-visibility:auto;contain-intrinsic-size:270px 200px}}article.sus{{border-color:#d08a20}}article label{{float:right;font-size:13px}}article:has(:checked){{outline:2px solid #c0392b}}article[hidden]{{display:none}}article summary{{font-size:inherit;opacity:1}}.why{{margin:4px 0;color:#b3700a;font-size:13px}}input[type=search]{{font:inherit;padding:4px 8px}}</style>
<header><b>{len(order)} kanji and parts</b><select id="g" aria-label="Show"><option value="">Everything</option><option value="m">My Manabi kanji and their parts ({len(mine)})</option><option value="p">Only parts ({len(parts)})</option></select><input type="search" id="q" aria-label="Search" placeholder="kanji, part or name"><label><input type="checkbox" id="s"{" checked" if sus else ""}> only suspicious ({sus})</label><label><input type="checkbox" id="w"> only marked wrong</label><button id="c">Copy marked kanji</button><span id="n" role="status"></span></header><main>{"".join(cards)}</main>
<script>const T={tales};
const fill=e=>e.querySelectorAll(":scope > [data-st]:empty").forEach(d=>d.innerHTML=T[d.dataset.st]||"");
document.addEventListener("toggle",e=>fill(e.target),true);
document.addEventListener("click",e=>{{const p=e.target.closest(".p");if(!p)return;const b=[...p.querySelectorAll("button")].find(x=>x.textContent=="story");if(b&&!e.target.closest("[onclick]"))b.click();const s=p.parentNode.querySelector(":scope > .ps");if(s)fill(s)}});
const A=[...document.querySelectorAll("article")],$=i=>document.getElementById(i);let M=new Set(JSON.parse(localStorage.rtkWrong||"[]"));
const draw=()=>{{const q=$("q").value.trim().toLowerCase();for(const a of A)a.hidden=!(a.dataset.g.includes($("g").value)&&(!q||a.dataset.s.includes(q)||q.includes(a.dataset.k))&&(!$("s").checked||a.classList.contains("sus"))&&(!$("w").checked||M.has(a.dataset.k)));$("n").textContent=M.size+" marked"}};
for(const a of A){{const b=a.querySelector("input");b.checked=M.has(a.dataset.k);b.onchange=()=>{{M[b.checked?"add":"delete"](a.dataset.k);localStorage.rtkWrong=JSON.stringify([...M]);draw()}}}}
for(const i of["q","s","w","g"])$(i).oninput=draw;$("c").onclick=()=>prompt("Copy these:",[...M].join(" "));draw()</script></html>''')
print("cards",len(cards),"suspicious",sus); mw.col.close()
