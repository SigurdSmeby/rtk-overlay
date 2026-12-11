import sys,re,collections,pathlib
P,B,SV=sys.argv[1:4]; sys.path[:0]=[P,B+"/addons21"]; sys.dont_write_bytecode=True
from anki.collection import Collection
import aqt, anki.lang; anki.lang.set_lang("en")
class MW:
    class addonManager: getConfig=staticmethod(lambda n:{})
mw=MW(); mw.col=Collection(B+"/User 1/collection.anki2"); aqt.mw=mw
import rtk_overlay as m
mw.pm=type("PM",(),{"profile":{}})()
R=m.RADICALS; notes={n["Kanji"]:n for n in (mw.col.get_note(i) for i in mw.col.find_notes(f'"note:Kanji - Heisig order (new edition)"'))}
main=lambda g:R.get(g,(g,))[0]
def svg(c):
    if len(c)!=1: return set()
    p=pathlib.Path(SV)/f"{ord(c):05x}.svg"
    return set(re.findall(r'kvg:(?:element|original)="([^"]+)"',p.read_text()))-{c} if len(c)==1 and p.exists() else set()
allk=[k for k in m.RTK if len(k)==1 and k in notes]
word={c for i in mw.col.find_notes("note:Manabi") for c in m.KANJI.findall(mw.col.get_note(i)["Word"])}

MAN={"⺈":2,"⻖":3,"⻏":3,"⺌":3,"⺍":3,"𠂉":2,"龶":4,"龷":4,"䒑":3,"丷":2,"𠆢":2,"㔾":2,"𠂇":2,"氺":5,"⻊":7,"龰":4,"𠫓":4,"𠃊":1,"乚":1,"㡀":8,"㐄":4,"亼":3,"龹":6,"𠃌":1,"𠂆":2,"丆":2,"𧘇":4,"罒":5,"爫":4,"覀":6,"艹":3,"辶":3,"衤":5,"飠":8,"丬":3,"彑":3,"彐":3,"丶":1,"㠯":5,"冎":6,"𡗗":5,"镸":7,"髟":10,"業":13,
# drawn shapes without parts of their own
"key":2,"tail feathers":5,"rag":4,"slingshot":2,"staples":4,"propeller":3,"eels":5,"belt":2,"plow":2,"single gate":4,"chair":1,"sparkler":4,"receipt":3,"staple gun":5,"tub":8,"celery":5,"stamp box":2,"antlers":4,"flag stapler":5,"コ":2,"乀":1,"舛":7,"电":5,"臽":8,"䍃":10,"herb pot":8}
def cnt(c):
    if c in MAN: return MAN[c]
    p=pathlib.Path(SV)/f"{ord(c):05x}.svg" if len(c)==1 else None
    return len(re.findall(r"<path ",p.read_text())) if p and p.exists() else None
def total(i,kids):
    return cnt(i) or (sum(t) if kids and all(t:=[total(n[0] or n[1][0],n[2]) for n in kids]) else None)
sub=collections.defaultdict(set); info={}; top={}
def visit(k,i,kids,istop):
    if kids:
        t=[(total(n[0] or n[1][0],n[2]) or 0)*int(next((x[1:] for x in n[1] if x[0]=='×'),1)) or None for n in kids]; c=cnt(i); ids="".join(n[0] or "<"+n[1][0]+">" for n in kids)
        if c and None not in t and sum(t)!=c:
            if istop: top[i]=(ids,sum(t)-c)
            else: sub[i,ids,sum(t)-c].add(k)
    for n in kids: visit(k,n[0] or n[1][0],n[2],False)
for k in allk: visit(k,k,m.tree(k),True)
miss=[x for x in sub if x[2]<0]; over=[x for x in sub if x[2]>0]
f=lambda L:" ".join(f"{i}={p}{d:+d}x{len(sub[i,p,d])}" for i,p,d in sorted(L,key=lambda x:-len(sub[x])))
print("SUBPARTS missing strokes",len(miss),"\n",f(miss)); print("SUBPARTS too many",len(over),"\n",f(over))
w={k:v for k,v in top.items() if k in word}
print("MANABI kanji, missing",sum(v[1]<0 for v in w.values()),"too many",sum(v[1]>0 for v in w.values()),"of",len(word))
print(" ".join(f"{k}={p}{d}" for k,(p,d) in w.items() if d<0)); print("OVER"," ".join(f"{k}={p}+{d}" for k,(p,d) in w.items() if d>1))
mw.col.close()
