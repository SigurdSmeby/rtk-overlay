import json,sys
src,dst=sys.argv[1:]; d=json.load(open(src))
ADD={"忄":["Data"],"糸":["Spidey","Venom"],"馬":["Trojan horse"],"亻":["Jedi","Chuck Norris"],"言":["Socrates"],"疒":["caveman"],"足":["peg leg","pirate"],"⻊":["peg leg","pirate"],"乂":["Wolverine"],"彡":["Mystique","Play-Doh"],"竹":["panda"],"共":["Noah's ark"],"豆":["Mr. Bean"],"匚":["cardboard box"],"夫":["Homer Simpson"],"辰":["Bruce Lee"],"文":["Scotsman"],"其":["chess rook"],"豕":["Miss Piggy"],"弓":["Legolas"],"玄":["Gandalf"],"幺":["Gandalf"],"曲":["Bender"],"工":["I-beam"],"彳":["The Flash"],"皮":["pelt"],"⻏":["slum"],"禺":["Jiminy Cricket"],"区":["Xbox"],"行":["boulevard"],"罒":["cyclops"],"龶":["Peter Pan"],"广":["Batcave"],"巴":["Rubik's Cube"],"氏":["business card"],"僉":["ice pick"],"者":["Pinocchio","Chucky","love doll"],"青":["Smurf"],"貝":["money"],"攵":["Hitler"],"門":["lesbians"],"冊":["hentai"],
"㓁":["paper punch"],"㐮":["grass skirt"],"丗":["buckle"],"寉":["turkey house"],"戉":["parade"],"マ":["ma","chop-seal"]}
# parts first, so the new ones get their nicknames too
for k in "学覚栄蛍労営巣単桜脳悩厳":
    for p in d[k][2]:
        if p[0]=="小": p[0]="⺍"
for k in "茶脊全舎企":
    for p in d[k][2]:
        if p[0]=="人": p[0]="𠆢"
ten,field=["十",["ten","needle"]],["田",["rice field","brains"]]
new={"単":[["⺍",["owl"]],field,ten],"敷":[p for p in d["敷"][2] if p[0]!="田"],"求":[["亠",["top hat"]],["氺",["grains of rice"]],["丶",["drop"]]],
"恵":[ten,field,["心",["heart"]]],"候":[["亻",["person","Mr. T"]],["丨",["stick"]],["",["key"]],["矢",["dart"]]]}
for k,v in new.items(): d[k][2]=json.loads(json.dumps(v))
n=0
for v in d.values():
    for p in v[2]:
        if p[0] not in ADD: continue
        names=[x for x in p[1] if x!="None" and x[0]!="×"]; times=[x for x in p[1] if x[0]=="×"]
        names+=[a for a in ADD[p[0]] if a.lower() not in {x.lower() for x in names}]
        n+=names+times!=p[1]; p[1]=names+times
for v in d.values():
    for g,x in v[2]: assert "None" not in x and (g not in ADD or {a.lower() for a in ADD[g]}<={y.lower() for y in x})
json.dump(d,open(dst,"w"),ensure_ascii=False,separators=(",",":"))
print("places updated",n,"| unused:",[g for g in ADD if not any(p[0]==g for v in d.values() for p in v[2])])
