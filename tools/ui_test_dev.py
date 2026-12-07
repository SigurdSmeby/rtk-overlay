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
import json,rtk_overlay as R
W=lambda:json.load(open(R.EDITS_FILE)) if R.EDITS_FILE.exists() else None
JP="""(()=>{const e=document.getElementById('rtk');if(!e)return null;return {open:e.open,stories:[...e.querySelectorAll('section>.s')].map(x=>(x.className+':'+x.textContent).slice(0,40)),head:e.querySelector('section').innerText.split('\\n').slice(0,3).join(' '),parts:[...e.querySelectorAll('.p .g')].map(x=>x.textContent).join(''),mix:[...e.querySelectorAll('.t .c')].map(x=>x.textContent).join('')}})()"""
def p(t,web=None): (web or mw.web).evalWithCallback(JP,lambda r:log(t,r))
def dlg(f):
    def go():
        d=QApplication.activeModalWidget(); log("dialog",d and d.windowTitle()); f(d)
    QTimer.singleShot(700,go)
def fill(d,story=None,names=None,parts=None,press="Save"):
    l=d.findChildren(QLineEdit)
    if story is not None: d.findChild(QPlainTextEdit).setPlainText(story)
    if names is not None: l[0].setText(names)
    if parts is not None: l[1].setText(parts)
    d.grab().save(OUT+"/edit.png"); B=QDialogButtonBox.StandardButton; d.findChild(QDialogButtonBox).button(getattr(B,press)).click()
def bad(d):
    def warn(): w=QApplication.activeModalWidget(); log("warning:",w.text()); w.close(); log("still open",d.isVisible(),"file",W()); d.reject()
    QTimer.singleShot(400,warn); fill(d,parts="角 zzz")
E_="document.querySelector('#rtk [data-edit]')"
def cfg(**k): mw.addonManager.writeConfig("rtk_overlay",{**R.settings(),**k})
def L(): return [json.loads(x) for x in R.LOG_FILE.read_text().splitlines()] if R.LOG_FILE.exists() else []
def wid(n): mw.web.evalWithCallback("[innerWidth,document.getElementById('rtk').offsetWidth,document.querySelectorAll('#rtk mark').length,[...document.querySelectorAll('#rtk mark')].map(x=>x.textContent).join()]",lambda r:log("window",n,"inner,panel,marks",r))
PT="[...document.querySelectorAll('#rtk .dev.%s')].find(x=>x.textContent.startsWith('%s'))"
USE="[...document.querySelectorAll('#rtk .u')].find(x=>x.textContent=='Use %s')"
ban=lambda t:log(t,rs.window and (rs.window.banner.isVisible(),rs.window.banner.text(),rs.window.remove.isVisible()))
def settle():
    cfg(width=500,dev_mode=False); rev("note:Manabi Word:誘う")
steps=[settle,lambda:None,ans]
for n in (600,900,1150,1434,2300): steps+=[lambda n=n:mw.resize(n,900),lambda n=n:wid(n)]
steps+=[lambda:mw.resize(1300,900),lambda:(cfg(dev_mode=True),mw.reviewer._showAnswer()),lambda:None,lambda:p("dev on"),
 lambda:mouse(mw.web,PT%("m","bend")),lambda:None,lambda:ban("clicked bend"),lambda:typ("animal legs"),lambda:None,lambda:p("results",rs.window.web),lambda:mouse(rs.window.web,USE%"ハ"),lambda:None,
 lambda:log("window after",rs.window,"禾 =",R.parts_text("禾")),lambda:p("card now"),lambda:log("LOG",L()),
 lambda:mouse(mw.web,PT%("g","ハ")),lambda:None,lambda:typ("誘"),lambda:None,lambda:mouse(rs.window.web,USE%"誘"),lambda:(ban("refused, still picking"),log("禾 =",R.parts_text("禾"))),lambda:rs.window.remove.click(),lambda:log("removed: 禾 =",R.parts_text("禾"),rs.window),
 lambda:mouse(mw.web,"[...document.querySelectorAll('#rtk button')].find(x=>x.dataset.do=='part:禾\\t')"),lambda:None,lambda:ban("add"),lambda:typ("丿"),lambda:None,lambda:mouse(rs.window.web,USE%"丿"),lambda:None,lambda:log("added: 禾 =",R.parts_text("禾")),
 lambda:rs.show_search("角"),lambda:None,lambda:mouse(rs.window.web,PT%("g","月")),lambda:None,lambda:ban("pick from search"),lambda:rs.window.cancel.click(),lambda:(ban("cancelled"),log("back at",rs.window.box.text())),lambda:rs.window.close(),
 lambda:[log("LOG",x) for x in L()],lambda:(log("DONE"),mw.close())]
def run(i=0):
    if i>=len(steps): return
    try: steps[i]()
    except Exception: log("FAIL",i,traceback.format_exc()); os._exit(1)
    QTimer.singleShot(900,lambda:run(i+1))
gui_hooks.profile_did_open.append(lambda:QTimer.singleShot(2500,run))
