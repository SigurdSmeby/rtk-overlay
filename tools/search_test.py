import sys,time
src=open(sys.argv[4]).read(); exec(src[:src.index("R=m.RADICALS")])
mw.pm=type("PM",(),{"profile":{}})()
class AM:
    def getConfig(s,n): return {}
mw.addonManager=AM(); import rtk_overlay.search as s
t=time.time(); ix=s.Index(); print("index s",round(time.time()-t,2),"words",len(ix.words))
for q in ["解く","解","氵","水","𠆢","マ","⺍","とく","食べました","water","Socrates","mr t","Mr. T","norris","key","spiderman","toku","to solve","２","<b>","(","zzzz","a","ma","人","x-ray"]:
    t=time.time(); p,o,w=ix.find(q); h=ix.html(q); print(q,"|",p,"| more",len(o),o[:5],"| words",len(w),w[:5],"| ms",int(1000*(time.time()-t)),"| kb",len(h)//1000)
assert ix.find("Socrates")[0]==["言"] and "亻" in ix.find("mr t")[0] and ix.find("解く")[0]==["解"] and ix.find("解く")[2][0]=="解く" and ix.find("key")[0][0]=="key" or print("CHECK")
assert "解" in ix.used_in["角"] and "解" in ix.used_in["⺈"] and "<b>" not in ix.html("<b>"); mw.col.close(); print("PASS")
