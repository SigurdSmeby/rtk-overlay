import sys,math
src=open(sys.argv[4]).read(); exec(src[:src.index("sub=collections")])
STOP=set("the a an and or of to in on at is are was were be been it its it's this that with for as by from you your i my he she his her they their them we our not no but so if then than when what who which how all one two can will would could have has had do does did up out into over just like get gets got there here only very more some any about also me him us mr t s d ll re ve m don".split())
def toks(s): return re.findall(r"[a-z][a-z'’-]*[a-z]|[a-z]",s.lower().replace("’","'"))
def stem(w):
    w=re.sub(r"'s$","",w)
    return w[:-1] if len(w)>4 and w.endswith("s") and not w.endswith("ss") else w
docs={}
for k in notes:
    st=m.all_stories(k,notes[k])
    if not st: continue
    bag=collections.Counter()
    for s in st:
        t=[stem(w) for w in toks(s)]; seen=set()
        for i,w in enumerate(t):
            if w not in STOP and len(w)>2: seen.add(w)
            if i+1<len(t) and (w not in STOP or len(w)<3 and w in("mr","t")) and (t[i+1] not in STOP or t[i+1]=="t"): seen.add(w+" "+t[i+1])
        bag.update(seen)
    docs[k]=bag
N=len(docs); df=collections.Counter(w for b in docs.values() for w in b)
use=collections.defaultdict(set); nms=collections.defaultdict(set); lab={}
def walk(k,t,d=1):
    for g,n,c in t:
        i=g or n[0]; use[i].add(k); nms[i]|={x for x in n if x[0]!="×"}; walk(k,c,d+1)
for k in docs: walk(k,m.tree(k))
allnm={i:{stem(w) for x in v|{R.get(i,("",""))[1]}|{m.RTK.get(i,[""])[0]} for w in toks(x)} for i,v in nms.items()}
inside={i:set() for i in use}
def desc(t): return {x for g,n,c in t for x in {g or n[0]}|desc(c)}
for i in use: inside[i]=desc(m.tree(i))
rows=[]
for i,ks in use.items():
    ks={k for k in ks if k!=i}
    if len(ks)<4: continue
    own=set(allnm[i]); 
    c=collections.Counter(w for k in ks for w in docs[k]); out=[]
    for w,n in c.items():
        if n<max(3,.08*len(ks)) : continue
        lift=(n/len(ks))/(df[w]/N); share=n/df[w]
        if lift<4 or share<.3: continue
        ws=set(w.split())
        if ws<=own or any(x in own for x in ws): continue
        if any(ws&allnm.get(j,set()) for j in inside[i]): continue
        out.append((n*math.log(lift),w,n,share))
    out.sort(reverse=True)
    if out: rows.append((len(ks),i,out[:7]))
best={}
for n,i,o in rows:
    for sc,w,c,sh in o:
        if sc>best.get(w,(0,))[0]: best[w]=(sc,i)
for n,i,o in sorted(rows,reverse=True):
    o=[x for x in o if best[x[1]][1]==i]
    if o: print(f"{i} n{n} have[{', '.join(sorted(nms[i]))[:70]}; {R.get(i,('',''))[1][:20]}] -> "+", ".join(f"{w} {c}/{df[w]}" for _,w,c,sh in o))
mw.col.close()
