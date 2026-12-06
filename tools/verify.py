import sys
src=open(sys.argv[4]).read(); exec(src[:src.index("sub=collections")])
ST={k:m.all_stories(k,notes[k]) for k in notes}
def desc(t): return {x for g,n,c in t for x in {g or n[0]}|desc(c)}
D={k:desc(m.tree(k)) for k in notes}
C="""亻:chuck norris|norris;亻:jedi;亻:pity (the|da) foo;忄:\\bdata\\b;忄:picard;攵:hitler;攵:taskmistress;疒:caveman;足:pirate;足:peg[- ]?leg;⻊:pirate;⻊:peg[- ]?leg;⻊:wooden leg;龰:peg[- ]?leg;乂:wolverine;彡:mystique;彡:play-?doh;彡:shape-?shifter
幺:gandalf;玄:gandalf;弓:legolas;弓:archer;馬:trojan;豕:miss piggy;其:chess;其:rook;者:love ?doll;者:ninja;者:chucky;者:pinocchio;夫:homer;辰:bruce lee;門:saloon;門:lesbian;共:noah;曲:bender;氏:business card;⻏:slum;区:x-?box
冊:hentai;文:scotsm|scottish;占:fortune[- ]?tell;行:boulevard;禺:jiminy;工:i-beam;巴:rubik;豆:mr\\.? bean;言:socrates;穴:hole;糸:spidey;糸:venom;糸:mary jane;竹:panda;⺶:lamb;羊:wool;隹:thanksgiving;米:condi;殳:launcher;殳:rocket;酉:alcohol;酉:whisky
斤:axe murderer|lumberjack;匚:cardboard;僉:ice ?pick;青:smurf;世:tarzan;舛:tom cruise;夾:sandwich;尺:flute;罒:cyclop;罒:mandala;白:bird;白:cocaine;扌:thief;戈:parade;龶:peter pan;龶:alice;火:flame;宀:roof;女:geisha|amazon;王:mr king|elvis;力:schwarzenegger|governator|terminator
昜:piggy ?bank;莫:graveyard;衤:cloak;頁:head;寸:temple;寸:glued?;吉:samurai;皮:pelt;由:brussel;于:potato;魚:nemo|sushi;鳥:bird;虫:bug;虍:tigger;反:anti-;召:seduc;且:bookshel;翟:futon;录:snot|broom;艹:flower;広:bat;广:batman|batcave;尸:flag;彳:flash;彳:going man|column;貝:money;𠂇:by (one|his|her|your|my).{0,6}side;卩:stamp;廴:stretch;阝:pinnacle;韋:locket"""
for e in C.replace("\n",";").split(";"):
    g,p=e.split(":",1); rx=re.compile(p,re.I); has=[k for k in notes if g in D[k] or k==g]; hit=[k for k in notes if any(rx.search(s) for s in ST[k])]; both=[k for k in hit if k in set(has)]
    if len(both)<3: continue
    ex=next(s for k in both for s in ST[k] if rx.search(s)); i=rx.search(ex).start()
    print(f"{g} {p}: {len(both)} of {len(hit)} (part in {len(has)}) {''.join(both[:8])} | …{ex[max(0,i-45):i+55]}…")
print("\n=== odd names")
seen=collections.defaultdict(set); cnt2=collections.Counter()
def w(t):
    for g,n,c in t:
        for x in n: seen[g or '-'].add(x)
        cnt2[g or n[0]]+=1; w(c)
for k in word: w(m.tree(k))
for g in seen:
    b=[x for x in seen[g] if x in("None","none","") or re.search(r"\d|\*|AM|\(|radical|counter|variant|mmeas|divingi|broken",x) and x[0]!="×"]
    if b: print(g,b,end=" ; ")
print("\n=== nameless:"," ".join(f"{g}{cnt2[g]}" for g in seen if not seen[g]-{"None"} and g not in R))
exp={}
for g in "亻人氵小刂⺍儿中屮爿丬土艹⺌丷彐𠃌冖宀卩廿天戍戉": print(g,sorted(seen[g]),R.get(g))
mw.col.close()
