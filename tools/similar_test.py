import sys,time
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
class AM:
    def getConfig(s,n): return {}
mw.addonManager=AM(); import rtk_overlay.words as w
t=time.time(); ws=w.my_words(); w.shapes(); print("first",round(time.time()-t,2)); mine=sorted(set(m.KANJI.findall("".join(ws))))
t=time.time(); out={k:w.similar(k) for k in mine}; print("ms each",1000*(time.time()-t)/len(mine))
print("kanji",len(mine),"counts",collections.Counter(len(v) for v in out.values()))
for k in "練待持解悩人水糸話読説険験検微末土緑輪詩時語結給終遠園講構職識織複腹復静清晴情観勧歓権疑何休体住銀根眠働動重種朝潮港": print(k,"".join(out.get(k,["-"])),end="  ")
import random; random.seed(4); print(); print("random:"," ".join(k+"→"+"".join(out[k]) for k in random.sample(mine,60))); mw.col.close()
