from common import *
from s1 import screen,widths
RANGE=(583,643); N=60; FULL="Oui."
def build():
    t,cur=screen(FULL); w=widths(t,FULL); on=[24,28,32,40]; f=np.arange(-1,N+2)
    def cx(fr): n=sum(fr>=o for o in on); return w[n]+.012
    k=ss(3,40,f); d=np.exp(lerp(np.log(.085),np.log(1.02),k)); e=ss(14,42,f); mid=w[-1]*.52
    pos=np.c_[lerp(.012,mid,e),-d+.0*f-.0009*np.maximum(f-40,0)*0,lerp(.07,.05,k)]; aim=np.c_[lerp(.012,mid,e),0*f,0*f+.07]
    camera(pos,aim,46,2.,None,shake=.0018,seed=3)
    def upd(fr):
        n=sum(fr>=o for o in on); t.data.body=FULL[:n]; t.hide_render=n==0; cur.location.x=cx(fr)
        cur.hide_render= 12<=fr<18 or 49<=fr<55
    return upd
