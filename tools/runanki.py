import sys,faulthandler
P,B=sys.argv[1:3]; sys.path.insert(0,P); sys.dont_write_bytecode=True
faulthandler.dump_traceback_later(80,exit=False)
sys.argv=["anki","-b",B,"-l","en"]
import aqt, aqt.profiles as p
p.ProfileManager.setDefaultLang=lambda self,idx:self.setLang("en")
aqt.run()
