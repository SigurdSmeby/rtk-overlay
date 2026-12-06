import os,traceback
from aqt import mw,gui_hooks
from aqt.qt import *
OUT,RUN=os.environ["RTK_OUT"],os.environ["RTK_RUN"]
def log(*a):
    with open(OUT+"/log.txt","a") as f: print(RUN,*a,file=f)
import rtk_overlay.search as rs
def setup():
    c=mw.col; did=c.decks.id("RTKSTATE"+RUN); mw.resize(1200,800)
    for a in mw.form.menuTools.actions():
        if a.shortcut().toString()=="Ctrl+Shift+K": log("shortcut on:",a.text())
def menu(t): return next(x for x in mw.form.menuTools.actions() if t in x.text())
JS="""(()=>{const e=document.getElementById('rtk');if(!e)return null;return {open:e.open,head:[...e.querySelectorAll('section')].map(s=>s.innerText.split('\\n').slice(0,2).join(' ')).slice(0,3),sum:[...e.querySelectorAll('.a summary')].map(x=>x.textContent)}})()"""
def ev(web,t): web.evalWithCallback(JS,lambda r:log(t,r))
def typ(q): rs.window.box.setFocus(); rs.window.box.clear(); QApplication.sendEvent(rs.window.box,QInputMethodEvent("",[])); e=QInputMethodEvent(); e.setCommitString(q); QApplication.sendEvent(rs.window.box,e)
def mouse(web,sel):
    def go(r):
        w=web.focusProxy(); z=web.zoomFactor(); p=QPointF(r[0]*z,r[1]*z); L,N=Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier
        for t,b in((QEvent.Type.MouseButtonPress,L),(QEvent.Type.MouseButtonRelease,Qt.MouseButton.NoButton)): QApplication.sendEvent(w,QMouseEvent(t,p,w.mapToGlobal(p),L,b,N))
    web.evalWithCallback("(()=>{const e=%s;e.scrollIntoView({block:'nearest'});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()"%sel,go)
def card(q):
    c=mw.col; ids=list(c.find_cards(q))[:1]; d=c.decks.by_name("Default")["id"]
    card=c.get_card(ids[0]); mw.moveToState("overview"); c.sched.unsuspend_cards(ids); c.sched.set_due_date(ids,"0")
    mw.state="review"; mw.reviewer.show=mw.reviewer.show
    mw.moveToState("review"); mw.reviewer.card=c.get_card(ids[0]); mw.reviewer.card.start_timer(); mw.reviewer._showQuestion()
ans=lambda:mw.reviewer._showAnswer()
def prev(q,kind):
    c=mw.col.get_card(mw.col.find_cards(q)[0]); h=gui_hooks.card_will_show(c.question() if kind.endswith("Question") else c.answer(),c,kind)
    i=h.find('<details id="rtk"'); log(kind,q,"panel" if i>=0 else "NO PANEL","open" if " open onmouse" in h[i:i+200] else "closed", c.note_type()["name"])
KQ='"note:Kanji - Heisig order (new edition)" Kanji:糸 '; RQ='"note:Kanji Radical English" Radical:水 '; TQ='"note:Travel Phrase" Japanese:*水*'
def dlg():
    def go():
        d=QApplication.activeModalWidget(); t=d.findChild(QTableWidget)
        for r in range(t.rowCount()):
            b=t.cellWidget(r,1); log("row",repr(t.item(r,0).text()),b.currentText(),[b.itemText(i) for i in range(b.count())][2:5])
            if t.item(r,0).text()=="Japanese Travel Phrases": b.setCurrentText("Japanese")
        b=t.cellWidget(0,1); b.setFocus(); w=QWheelEvent(QPointF(5,5),QPointF(5,5),QPoint(0,-120),QPoint(0,-120),Qt.MouseButton.NoButton,Qt.KeyboardModifier.NoModifier,Qt.ScrollPhase.NoScrollPhase,False); QApplication.sendEvent(b,w); log("wheel leaves",b.currentText())
        d.grab().save(OUT+"/dialog.png"); d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
    QTimer.singleShot(600,go); menu("RTK Overlay").trigger()
def rev(q):
    c=mw.col; did=c.decks.id("RTKK"+RUN+str(abs(hash(q)))); ids=list(c.find_cards(q))[:1]; mw.pm.profile["rtk_overlay_open"]=True
    c.set_deck(ids,did); c.sched.unsuspend_cards(ids); c.sched.set_due_date(ids,"0"); c.decks.select(did); mw.moveToState("overview"); QTimer.singleShot(500,lambda:mw.moveToState("review"))
steps=[lambda:mw.resize(1200,800)]
for n,q in (("k1",KQ+"card:1"),("k2",KQ+"card:2"),("r1",RQ+"card:1"),("r2",RQ+"card:2")):
    steps+=[lambda q=q:rev(q),lambda:None,lambda n=n:ev(mw.web,n+" question"),ans,lambda:None,lambda n=n:ev(mw.web,n+" answer"),lambda n=n:mw.grab().save(OUT+"/"+n+".png")]
steps+=[lambda:(log("DONE"),mw.close())]
def run(i=0):
    if i>=len(steps): return
    try: steps[i]()
    except Exception: log("FAIL",i,traceback.format_exc()); os._exit(1)
    QTimer.singleShot(900,lambda:run(i+1))
gui_hooks.profile_did_open.append(lambda:QTimer.singleShot(2500,run))
