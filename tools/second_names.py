import sys
src=open(sys.argv[4]).read(); exec(src[:src.index("sub=collections")])
CHAR="""Mystique|Mr. Bean|Gandalf|Wolverine|Peter Pan|nelson|The Flash|Homer Simpson|Batcave|Legolas|Noah's ark|Mr. T|Jedi|Chuck Norris|Miss Piggy|arnold|Smurf|spiderman|Spidey|Venom|freud|Data|Rubik's Cube|Xbox|Pinocchio|Chucky|Bender|Jiminy Cricket|Trojan horse|Bruce Lee|Socrates|panda|caveman|pirate|cyclops|Scotsman|billy connolly|tarzan|zorro|john cleese|churchill|chaplin|macbeth|fafner|mao|mother teresa|musashimaru|wayne slob|fred astaire|pegasus|st. bernard|zombie|batman""".split("|")
low={c.lower() for c in CHAR}; CRUDE={"hitler","hentai","lesbians","love doll","shit"}
use=collections.defaultdict(set); first=collections.defaultdict(collections.Counter)
def walk(k,t):
    for g,n,c in t:
        p=g or n[0]; use[p].add(k); names=[x for x in n if x[0]!="×"]
        first[p][(re.split("[,;]",m.RADICALS.get(g,("",""))[1])[0].strip() or (names or [""])[0])]+=1; walk(k,c)
for k in m.RTK:
    if m.RTK[k][0]: walk(k,m.tree(k))
text={k:" \n ".join(m.RTK[k][1]) for k in m.RTK}
def count(p,n):
    rx=re.compile(r"(?<!\w)(?:"+"|".join(m.spellings(x) for x in [n,*m.WRITTEN.get(n.lower(),())])+r")(?!\w)",re.I); return sum(bool(rx.search(text[k])) for k in use[p] if k!=p)
out={};why={}
for p in use:
    f=first[p].most_common(1)[0][0]; cand=[n for n in m.names_of(p) if n.lower()!=f.lower() and n.lower() not in CRUDE|m.TOO_COMMON|{"that","turn","too much","truth","a"} and len(n)>2 and not re.search(r"[(*]",n) and n.lower()[:5]!=f.lower()[:5]]
    if not f or not cand: continue
    c={n:count(p,n) for n in cand}; w=count(p,f); ch=[n for n in cand if n.lower() in low and c[n]>=4]
    best=max(ch,key=c.get) if ch else max(cand,key=c.get)
    top=max(cand,key=c.get)
    if ch and c[best]<10 and c[top]>5*c[best]: ch=[]; best=top  # 广: cave is far more common than Batcave
    if ch or c[best]>=3 and c[best]>w: out[p]=best; why[p]=(len(use[p]),f,w,c[best],bool(ch))
json.dump(out,open(sys.argv[5]+"/second.json","w"),ensure_ascii=False) if (json:=__import__("json")) else 0
print(len(out)); print("CHARACTERS"," ; ".join(f"{p} {why[p][1]}, {n} ({why[p][3]})" for p,n in out.items() if why[p][4])); print("ORDINARY"," ; ".join(f"{p} {why[p][1]}({why[p][2]}), {n} ({why[p][3]})" for p,n in sorted(out.items(),key=lambda x:-why[x[0]][0]) if not why[p][4])[:7000]); mw.col.close()
