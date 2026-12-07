import sys,time
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
class AM:
    def getConfig(s,n): return {}
mw.addonManager=AM(); import rtk_overlay.search as s
t=time.time(); ix=s.Index(); print("index s",round(time.time()-t,2),"words",len(ix.words))
for q in ["解く","解","氵","水","𠆢","マ","⺍","とく","食べました","water","Socrates","mr t","Mr. T","norris","key","spiderman","toku","to solve","２","<b>","(","zzzz","a","ma","人","x-ray"]:
    t=time.time(); p,o,w=ix.find(q); h=ix.html(q); print(q,"|",p,"| more",len(o),o[:5],"| words",len(w),w[:5],"| ms",int(1000*(time.time()-t)),"| kb",len(h)//1000)
assert ix.find("Socrates")[0]==["言"] and "亻" in ix.find("mr t")[0] and ix.find("解く")[0]==["解"] and ix.find("解く")[2][0]=="解く" and ix.find("key")[0][0]=="key" or print("CHECK")
assert "解" in ix.used_in["角"] and "解" in ix.used_in["⺈"] and "<b>" not in ix.html("<b>"); 
import rtk_overlay.frequency as f; G="Exact matches in the Global word list"
t=time.time(); ix.rate(); print("rated",len(ix.tags),"of",len(ix.words)); print("without:",[w for w in ix.words if w not in ix.tags][:40])
ix.words={"説明(する)":("せつめい","","explanation"),"辛い":("からい","","spicy"),"解く":("とく","toku","to solve"),"解き方":("ときかた","","way to solve")}; ix.rate(); own=lambda h:h.split("Your words")[1].split("</section>")[0]
assert f.matches("解く")[0][0]==("解く","とく") and ("解く","とく") in dict(f.matches("とく"))
h=ix.html("解く"); head=h.split('class="e"')[0]; assert own(h).count("in the frequency list")==1 and "とく" not in head.split("Your words")[0].replace("ほどく","")
h=ix.html("とく"); assert G in h and h.index(G)<h.index("Your words") and h.split(G)[1].split("</section>")[0].count('class="w"')<=5 and "find:得" in h
h=ix.html("すみません"); assert G in h and "Nothing found" not in h; assert "Nothing found" in ix.html("すみませんんん") and G not in ix.html("water") and G not in ix.html("とく",picking=True)
h=ix.html("人"); assert h.index("person")<h.index(G)
h=ix.html("説明"); assert "#"+str(f.readings("説明")[0][1]) in own(h) and "せつめい" not in h.split("Your words")[0]
assert "#26422" in own(ix.html("からい")) and "#1968" not in own(ix.html("からい")) and "frequency list" in ix.html("明").split("Your words with")[1] and "frequency list" in own(ix.html("explanation"))
AM.getConfig=lambda s,n:{"word_frequency":False}; ix.rate(); assert "frequency list" not in own(ix.html("とく")); assert "Exact" not in ix.html("とく"); AM.getConfig=lambda s,n:{"word_list":"anime"}; ix.rate(); assert "in the Anime word list" in ix.html("とく"); AM.getConfig=lambda s,n:{}
for q in ("とく","人","食べる"):
    t=time.time(); ix.html(q); print(q,"ms",int(1000*(time.time()-t)))
open(sys.argv[5],"w").write('<!doctype html><meta charset=utf8><body class=nightMode>'+m.STYLE+s.PAGE+"<script>show("+m.json.dumps(s.Index().html("明")).replace("</","<\\/")+",15)</script>")
mw.col.close(); print("PASS")
