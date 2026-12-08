import os,traceback
from aqt import mw,gui_hooks
from aqt.qt import *
OUT,RUN=os.environ["RTK_OUT"],os.environ["RTK_RUN"]
def log(*a):
    with open(OUT+"/log.txt","a") as f: print(RUN,*a,file=f)
def setup():
    c=mw.col; did=c.decks.id("RTKSTATE"+RUN); ids=[c.find_cards(f"note:Manabi Word:{w}")[0] for w in("解く","転ぶ","何")]
    c.set_deck(ids,did); c.sched.set_due_date(ids,"0"); c.decks.select(did); mw.resize(1200,800); mw.moveToState("overview")
def st(t): mw.web.evalWithCallback("(()=>{const e=document.getElementById('rtk');return e?[e.open,e.offsetWidth]:null})()",lambda r:log(t,mw.reviewer.card.note()["Word"],r,"saved",mw.pm.profile.get("rtk_overlay_open")))
click=lambda:mw.web.eval("document.querySelector('#rtk summary').click()")
ans=lambda:mw.reviewer._showAnswer(); nxt=lambda:mw.reviewer._answerCard(3)
start=[setup,lambda:None,lambda:mw.moveToState("review"),lambda:None]
def act(): return [x for x in mw.form.menuTools.actions() if "RTK" in x.text()]
def drive():
    def go():
        d=QApplication.activeModalWidget()
        for k,v in dict(width=520,text_size=18).items(): d.findChild(QSpinBox,k).setValue(v)
        [l.setCurrentIndex(l.findData(1)) for l in (d.findChild(QComboBox,"levels"),d.findChild(QComboBox,"stories"))]
        next(c for c in d.findChildren(QComboBox) if c.findText("Left")>=0).setCurrentText("Left"); d.findChild(QCheckBox).setChecked(True); d.grab().save(OUT+"/dialog.png"); d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
    QTimer.singleShot(500,go)
J="""(()=>{const e=document.getElementById('rtk');if(!e)return null;const v=x=>x.offsetParent!==null;const q=s=>[...e.querySelectorAll(s)];return {open:e.open,x:e.offsetLeft,w:e.offsetWidth,font:getComputedStyle(e).fontSize,parts:q('.g').filter(v).map(x=>x.textContent).join(''),stories:q('section>.s').filter(v).length,partStories:q('.ps .s').filter(v).length,more:q('.more summary').map(x=>x.textContent).join(),moreShown:q('.more .s').filter(x=>x.checkVisibility()).length,focus:document.activeElement.tagName}})()"""
def look(t): mw.web.evalWithCallback(J,lambda r:log(t,mw.reviewer.card.note()["Word"],r))
def mouse(sel):
    def go(r):
        w=mw.web.focusProxy(); z=mw.web.zoomFactor(); p=QPointF(r[0]*z,r[1]*z); L,N=Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier
        for t,b in((QEvent.Type.MouseButtonPress,L),(QEvent.Type.MouseButtonRelease,Qt.MouseButton.NoButton)): QApplication.sendEvent(w,QMouseEvent(t,p,w.mapToGlobal(p),L,b,N))
    mw.web.evalWithCallback("(()=>{const e=%s;e.scrollIntoView({block:'nearest'});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()"%sel,go)
B="[...document.querySelectorAll('#rtk button')].find(b=>b.textContent==='%s')"
steps=start+[lambda:look("defaults"),lambda:(drive(),act()[0].trigger()),lambda:log(mw.addonManager.getConfig("rtk_overlay")),ans,lambda:look("answer, new settings"),
 lambda:mouse(B%"+ parts"),lambda:look("clicked + parts"),lambda:mouse(B%"story"),lambda:look("clicked story"),lambda:mouse("document.querySelector('#rtk .more summary')"),lambda:look("clicked more"),
 nxt,lambda:look("next question"),lambda:(log("DONE"),mw.close())]
def run(i=0):
    if i>=len(steps): return
    try: steps[i]()
    except Exception: log("FAIL",i,traceback.format_exc()); os._exit(1)
    QTimer.singleShot(900,lambda:run(i+1))
gui_hooks.profile_did_open.append(lambda:QTimer.singleShot(2500,run))
