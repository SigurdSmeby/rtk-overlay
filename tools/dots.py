import json,sys,re,pathlib,collections
d=json.load(open(sys.argv[1])); V=pathlib.Path(sys.argv[2])
def types(k):
    p=V/(f"{ord(k):05x}.svg" if len(k)==1 else "none")
    return re.findall(r'<path[^>]*kvg:type="([^"]*)"',p.read_text()) if len(k)==1 and p.exists() else None
def els(k):
    p=V/(f"{ord(k):05x}.svg" if len(k)==1 else "none"); return set(re.findall(r'kvg:(?:element|original)="([^"]+)"',p.read_text())) if len(k)==1 and p.exists() else set()
for g in "丶丿":
    print("#####",g, collections.Counter(tuple(p[1]) for v in d.values() for p in v[2] if p[0]==g).most_common(8))
    for k,v in d.items():
        ps=[p[0] or f"<{p[1][0]}>" for p in v[2]]
        if g in ps:
            t=types(k); print(k,v[0],"="," ".join((p[0] or "<"+p[1][0]+">")+"".join(x for x in p[1] if x[0]=="×") for p in v[2]),"|",None if t is None else "".join(x[0] if x else "?" for x in t),"| svg has","".join(x for x in "丶丿" if x in els(k)),"| used in",sum(any(q[0]==k for q in w[2]) for w in d.values()))
