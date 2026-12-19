# -*- coding: utf-8 -*-
"""Portable behaviour of the Liquid Glass gallery. Only a saved style leaves this module."""
from __future__ import division
import math
import time
from liquidglass.catalog import CATALOG,COMMON,ID,PAGES,POPCODE,RECT,REELS,contains,hint,match
from liquidglass.model import Spring,clamp,pair,SLIDE,DRAG,PRESS

STYLE={'theme':0,'style':0,'power':100,'dial':True,'star':False}
TABS={'nav':4,'style':3,'kind':3,'direction':3}
DELTAS={'minus':-1,'plus':1,'zero':0,'less':-10,'dec':-1,'inc':1,'more':10,'reset':0,'number':1}
# Toast numbers index the gallery font. The newest is always closest to the bottom.
SAVED,FAILED,RECORDED,RESTORED,NAMED,DATE,RESET,FAV,UNFAV,LOADED,EMPTY,PLAY,PAUSE=range(1,14)
INFO,SUCCESS,WARN=14,15,16
REEL_MIN=(1970,1,1,0,0)
REEL_MAX=(2099,12,31,23,59)


def settings(raw):
    state=dict(STYLE)
    if isinstance(raw,dict):
        for key,limit in [('theme',3),('style',2),('power',150)]:
            if isinstance(raw.get(key),(int,float)) and 0<=raw[key]<=limit:
                state[key]=int(raw[key])
        for key in ('dial','star'):
            if raw.get(key) in (0,1):
                state[key]=bool(raw[key])
    return state


def days(y,m):
    if m==2:
        return 28+int(y%4==0 and (y%100!=0 or y%400==0))
    return 30 if m in (4,6,9,11) else 31


def locally():
    try:
        return list(time.localtime()[:5])
    except (AttributeError,ValueError,OverflowError):
        return [2026,1,1,12,0]


def text_value(v):
    if isinstance(v,bytes):
        return v.decode('utf-8','replace')
    return v or u''


def unit(a,b):
    return pair(512.+a*2560.,512.+b*2560.)


def position_pair(a,b):
    return pair(256.+a*1100.,512.+b*2560.)


class Reel(object):
    """Five snapping columns. Date boundaries are derived from the selected month."""
    def __init__(self):
        self.reset(locally())

    def reset(self,values):
        self.value=list(values)
        self.value[0]=int(clamp(self.value[0],1970,2099))
        self.display=[Spring() for i in range(5)]
        self.active=None

    def maximum(self,i):
        return days(*self.value[:2]) if i==2 else REEL_MAX[i]

    def set(self,i,wanted):
        old=self.value[i]
        low=REEL_MIN[i]
        high=self.maximum(i)
        n=int(clamp(wanted,low,high)) if i==0 else int((wanted-low)%(high-low+1)+low)
        self.value[i]=n
        delta=n-old if i==0 else wanted-old
        self.display[i].x-=delta
        if i<2 and self.value[2]>self.maximum(2):
            self.value[2]=self.maximum(2)
            self.display[2]=Spring()

    def start(self,p):
        self.active=min(range(5),key=lambda i:abs(p[0]-REELS[i]))
        self.original=self.value[:]
        self.moved=0
        self.velocity=0.
        self.elapsed=0.
        self.last=0.
        self.display[self.active]=Spring()

    def move(self,dy):
        i=self.active
        amount=-dy/34.
        if amount!=self.last:
            instant=(amount-self.last)/max(1./120.,self.elapsed)
            self.velocity=.38*self.velocity+.62*clamp(instant,-36.,36.)
            self.elapsed=0.
            self.last=amount
        n=int(math.floor(amount+.5))
        self.set(i,self.value[i]+n-self.moved)
        self.display[i].x=amount-n
        self.moved=n

    def land(self,p,drag,cancelled):
        i=self.active
        self.active=None
        if cancelled:
            self.reset(self.original)
            return
        if not drag:
            extra=int(clamp(math.floor((p[1]-251.)/34.+.5),-2,2))
        else:
            v=self.velocity*max(0.,1.-self.elapsed/.11)
            extra=int(round(v*.12))
            self.display[i].v=v
        self.set(i,self.value[i]+extra)

    def step(self,dt):
        if self.active is not None:
            self.elapsed+=dt
        for i,s in enumerate(self.display):
            if self.active!=i:
                s.step(0.,(18.,.88),dt)

    def vectors(self):
        # Fraction of one row is kept separate from the year to preserve precision.
        v=self.value
        q=[clamp(s.x,-7.99,7.99) for s in self.display]
        return [float((v[0]-1970)+256*(v[1]+16*(v[2]+32*self.maximum(2)))),
                float(v[3]+32*v[4]+2048*int(2048+q[0]*256)),
                pair(2048.+q[1]*256.,2048.+q[2]*256.),pair(2048.+q[3]*256.,2048.+q[4]*256.)]


class Gallery(object):
    def __init__(self,saved=None):
        self.saved=settings(saved) if saved else None
        self.state=settings(saved)
        self.page,self.kind,self.direction=0,0,0
        self.nav=Spring()
        self.style=Spring(self.state['style'])
        self.power=Spring(self.state['power']/150.)
        self.dial=Spring(self.state['dial'])
        self.live=True
        self.run=Spring(1.)
        self.day=self.frozen=.5
        self.recorded=None
        self.count=0
        self.counter=Spring()
        self.slide=Spring()
        self.drop=Spring(1.)
        self.saving=self.confirmed=self.badge=0.
        self.badge_speed=1.
        self.hover=self.active=self.held=None
        self.pointer=(456.,30.)
        self.press,self.grow=Spring(),Spring()
        self.pressure=dict((name,Spring()) for name in list(TABS)+['range','live','hold'])
        self.tab=dict((name,Spring()) for name in ('kind','direction'))
        self.tab.update({'nav':self.nav,'style':self.style})
        self.dragging=False
        self.age=0.
        self.popup=self.surface=None
        self.bloom,self.sub=Spring(),Spring()
        self.popup_hover=None
        self.toasts=[]
        self.reel=Reel()
        self.picked=None
        self.query=self.label=self.title=u''
        self.results=match(u'')
        self.offset=0
        self.edit=None
        self.shake=0.
        self.clear=[Spring(),Spring()]
        self.sync=0
        self.reveal=None
        self.flash=0.
        self.fold=0
        self.folds=[Spring(1.),Spring(),Spring()]
        self.playing=True
        self.photo=0
        self.carousel=Spring()
        self.timer=0.
        self.turn=-1.
        self.old_theme=0
        self.muted=False

    def cancel(self):
        if self.held:
            self.release(self.pointer,self.held[1],True)
        self.pop(None)
        self.edit=None
        self.focus(None)
        self.toasts=[]
        self.turn=-1.
        self.saving=self.shake=self.confirmed=0.
        self.surface=None
        self.bloom=Spring()

    def pop(self,name):
        self.popup=name
        self.popup_hover=None
        if name:
            if self.surface!=name and not (name in ('prefs','submenu') and self.surface in ('prefs','submenu')):
                self.bloom=Spring()
            self.surface=name
            self.toasts=[]
        if name!='results':
            self.edit=None

    def back(self):
        if self.popup=='submenu':
            self.pop('prefs')
        elif self.popup or self.edit:
            self.pop(None)
        else:
            return 'close'

    def goto(self,index,reveal=None):
        self.page=int(clamp(index,0,3))
        self.reveal=reveal
        self.flash=1.85 if reveal else 0.
        self.pop(None)
        self.toasts=[]
        self.shake=0.
        self.hover=self.active=None

    def set_text(self,name,text):
        value=text_value(text)
        if name=='search' and value!=self.query:
            self.query=value
            self.results=match(value)
            self.offset=0
            self.edit='search'
            self.pop('results')
        elif name=='input' and self.label!=value:
            self.label=value
            self.shake=0.
            self.edit='input'
            self.pop_input()

    def pop_input(self):
        self.popup=self.popup_hover=None
        self.edit='input'

    def clear_field(self,field):
        self.set_text(field,u'')
        self.sync+=1

    def submit(self):
        value=self.label.strip()
        if 2<=len(value)<=10 and not any(c in u'\n\r\t\u00a7' for c in value):
            self.title=value
            self.label=value
            self.edit=None
            self.shake=0.
            self.sync+=1
            self.notify(NAMED)
            return True
        self.shake=2.6
        return False

    def menu_items(self):
        if self.popup=='modal':
            return ('cancel','confirm')
        if self.popup=='prefs':
            return ('row0','row1','row2','sub')
        if self.popup=='submenu':
            return ('radio0','radio1','radio2')
        length=3 if self.popup=='quick' else 4
        if self.popup=='results':
            length=min(4,len(self.results)-self.offset)
        return tuple('row%d'%i for i in range(length))

    def enter(self):
        if self.edit=='input':
            self.submit()
        elif self.popup:
            choices=self.menu_items()
            if choices:
                self.choose(self.popup_hover if self.popup_hover in choices else choices[0])

    def wheel(self,p,delta):
        if self.held or self.turn>=0.:
            return
        name=self.hit(p)
        if self.popup=='results':
            self.choose('moreResults' if delta>0 else 'prevResults')
        elif self.popup:
            self.navigate(40 if delta>0 else 38,p)
        elif name=='reel':
            i=min(range(5),key=lambda j:abs(p[0]-REELS[j]))
            self.reel.set(i,self.reel.value[i]+delta)
        elif name in ('slides','dots','play','prev','next'):
            self.set_photo(self.photo+delta)
        elif name=='range':
            self.state['power']=int(clamp(self.state['power']-delta*5,0,150))
        elif name=='number' or name=='group':
            self.count=int(clamp(self.count-delta,0,9999))

    def navigate(self,code,p):
        if self.held or self.turn>=0. or self.edit=='input':
            return
        if 49<=code<=52:
            if not self.popup and not self.edit:
                self.goto(code-49)
            return
        direction=1 if code in (39,40) else -1
        if self.popup:
            choices=self.menu_items()
            if self.popup=='results' and code in (37,39):
                return  # The text caret owns left and right.
            if self.popup=='prefs' and code==39:
                self.pop('submenu')
                self.popup_hover='radio%d'%self.state['style']
                return
            if self.popup=='submenu' and code==37:
                self.pop('prefs')
                self.popup_hover='sub'
                return
            if not choices:
                return
            if self.popup_hover in choices:
                i=choices.index(self.popup_hover)+direction
                if self.popup=='results' and i>=len(choices) and self.offset+4<len(self.results):
                    self.offset+=4
                    self.popup_hover='row0'
                    return
                if self.popup=='results' and i<0 and self.offset>=4:
                    self.offset-=4
                    self.popup_hover='row3'
                    return
                self.popup_hover=choices[i%len(choices)]
            else:
                self.popup_hover=choices[0 if direction>0 else -1]
        elif self.hover=='reel' and code in (38,40):
            self.wheel(p,direction)
        elif self.hover=='range':
            up=code in (38,39)
            self.state['power']=int(clamp(self.state['power']+(5 if up else -5),0,150))
        elif self.hover in ('style','direction','kind'):
            new=(self.tab_target(self.hover)+direction)%3
            if self.hover=='style':
                self.state['style']=new
            else:
                setattr(self,self.hover,new)
        elif self.hover in ('fold0','fold1','fold2') and code in (38,40):
            self.fold=(self.fold+direction)%3
        elif self.page==3 and self.hover!='nav':
            self.set_photo(self.photo+direction)
        elif code in (37,39):
            self.goto((self.page+direction)%4)

    def notify(self,code):
        if self.muted and code not in (FAILED,INFO,SUCCESS,WARN,RESET):
            return
        self.toasts.insert(0,[code,0.])
        self.toasts=self.toasts[:3]

    def feedback(self,ok):
        if ok:
            self.saved=dict(self.state)
            self.saving=1.2
        self.notify(SAVED if ok else FAILED)

    def record(self):
        self.recorded=self.day if self.live else self.frozen
        self.count=min(9999,self.count+1)
        self.confirmed=1.15
        self.notify(RECORDED)

    def set_live(self,live):
        if self.live and not live:
            self.frozen=self.day
        self.live=live

    def set_photo(self,index):
        self.photo=index
        self.timer=0.

    def choose(self,name):
        pop=self.popup
        if name=='sub':
            self.pop('submenu')
            return
        if name=='searchclear':
            self.clear_field('search')
            self.pop('results')
            return
        if name in ('moreResults','prevResults'):
            self.offset=int(clamp(self.offset+(4 if name=='moreResults' else -4),0,
                                  max(0,4*((len(self.results)-1)//4))))
            return
        if name in ('popup','search'):
            return
        self.pop(None)
        if name in ('confirm','cancel'):
            if name=='confirm':
                self.state=dict(STYLE)
                self.count,self.direction,self.kind=0,0,0
                self.title=self.label=self.query=u''
                self.results=match(u'')
                self.offset=0
                self.sync+=1
                self.muted=False
                self.set_live(True)
                self.recorded=self.picked=None
                self.reel.reset(locally())
                self.playing=True
                self.carousel=Spring()
                self.set_photo(0)
                self.notify(RESET)
        elif name and name.startswith('row'):
            i=int(name[-1])
            if pop=='results' and self.offset+i<len(self.results):
                item=CATALOG[self.results[self.offset+i]]
                self.goto(item[2],item[3])
            elif pop in ('palette','swatches'):
                self.state['theme']=i
            elif pop=='quick':
                if i==0:
                    self.record()
                if i==1:
                    self.state=settings(self.saved)
                    self.notify(LOADED if self.saved else EMPTY)
                if i==2:
                    self.set_live(not self.live)
                    self.notify(PLAY if self.live else PAUSE)
            elif pop in ('prefs','submenu'):
                if i==0:
                    self.state['dial']=not self.state['dial']
                elif i==1:
                    self.muted=not self.muted
                elif i==2:
                    self.playing=not self.playing
        elif name and name.startswith('radio'):
            self.state['style']=int(name[-1])

    def fold_bounds(self,i):
        return (584.,134.+66.*i+104.*sum(s.x for s in self.folds[:i]),328.,52.+104.*self.folds[i].x)

    def overlay_hit(self,p):
        name=self.popup
        if not name:
            return
        if name=='modal':
            for key in ('confirm','cancel'):
                if contains(RECT[key],p):
                    return key
        if name=='results' and contains(RECT['search'],p):
            return 'searchclear' if self.query and p[0]>322 else 'search'
        if name=='submenu':
            if contains(RECT['submenu'],p):
                return 'radio%d'%int(clamp((p[1]-233.)/42.,0.,2.))
            name='prefs'
        if not contains(RECT[name],p):
            return 'outside'
        x,y,w,h=RECT[name]
        if name=='swatches':
            if p[1]<y+43:
                return 'popup'
            return 'row%d'%int(clamp((p[0]-x-11)/56.,0.,3.))
        if name=='results':
            if p[1]>y+182:
                if p[0]>=316 and self.offset+4<len(self.results):
                    return 'moreResults'
                if 265<=p[0]<316 and self.offset>0:
                    return 'prevResults'
                return 'popup'
            i=int(clamp((p[1]-y-7.)/43.,0.,3.))
            return 'row%d'%i if i+self.offset<len(self.results) else 'popup'
        if name=='modal':
            return 'popup'
        if name in ('prefs','quick','palette'):
            i=int(clamp((p[1]-y-6.)/42.,0.,2. if name=='quick' else 3.))
            return 'sub' if name=='prefs' and i==3 else 'row%d'%i

    def hit(self,p):
        if self.turn>=0.:
            return
        if self.popup:
            return self.overlay_hit(p)
        for i,item in enumerate(self.toasts):
            if contains((608,451-54*i,304,44),p):
                return 'dismiss%d'%i
        for row in COMMON:
            if contains(row[1:],p):
                return row[0]
        if self.page==1:
            if self.query and contains(RECT['searchclear'],p):
                return 'searchclear'
            if self.label and contains(RECT['inputclear'],p):
                return 'inputclear'
        if self.page==2:
            for i in range(3):
                if contains(self.fold_bounds(i),p):
                    return 'fold%d'%i
        for row in PAGES[self.page]:
            if contains(row[1:],p):
                return row[0]
        return None

    def focus(self,name):
        if self.popup and self.hover!=name:
            self.popup_hover=name
        self.hover=name
        if name!=self.active and name and not self.held:
            self.grow=Spring()
            self.press=Spring()
            self.active=name

    def tab_target(self,name):
        if name=='nav':
            return self.page
        if name=='style':
            return self.state['style']
        return getattr(self,name)

    def down(self,p,touch):
        if self.held or self.turn>=0.:
            return
        name=self.hit(p)
        self.focus(name)
        if self.popup:
            self.popup_hover=name
        self.held=(name,touch)
        self.pointer=self.start=p
        self.dragging=False
        self.elapsed=0.
        self.last_move=0.
        self.velocity=0.
        self.last_x=p[0]
        if name not in ('input','search','searchclear','inputclear'):
            self.edit=None
        if name=='hold':
            self.gripped=p[0]<=54. and not self.confirmed
            self.goal=0.
        elif name=='range':
            self.initial=self.state['power']
            self.start_value=self.initial/150.
            if abs(p[0]-650.-clamp(self.start_value*188.,16.5,171.5))>19.:
                self.start_value=clamp((p[0]-650.)/188.,0.,1.)
                self.state['power']=int(self.start_value*150.+.5)
        elif name in TABS:
            self.goal=self.tab_target(name)
        elif name=='reel':
            self.reel.start(p)
        elif name=='slides':
            self.goal=self.photo
            self.timer=0.
        elif name=='live':
            self.goal=float(self.live)

    def move(self,p,touch):
        if not self.held or self.held[1]!=touch:
            return
        name=self.held[0]
        self.pointer=p
        dx,dy=p[0]-self.start[0],p[1]-self.start[1]
        if dx*dx+dy*dy>9.:
            self.dragging=True
        if p[0]!=self.last_x:
            speed=(p[0]-self.last_x)/max(.008,self.elapsed-self.last_move)
            self.velocity=.55*speed+.45*self.velocity
            self.last_x=p[0]
            self.last_move=self.elapsed
        if name=='range':
            self.state['power']=int(.5+150.*clamp(self.start_value+dx/188.,0.,1.))
        elif name=='hold' and self.gripped:
            self.goal=clamp(dx/232.,0.,1.)
        elif name in TABS and self.dragging:
            x,y,w,h=RECT[name]
            self.goal=clamp((p[0]-x-4.)/(w-8.)*TABS[name]-.5,0.,TABS[name]-1.)
        elif name=='live' and self.dragging:
            self.goal=clamp(float(self.live)+dx/30.,0.,1.)
        elif name=='reel':
            self.reel.move(dy)
        elif name=='slides':
            self.goal=self.photo-clamp(dx/350.,-1.2,1.2)

    def release(self,p,touch,cancelled=False):
        if not self.held or self.held[1]!=touch:
            return
        name=self.held[0]
        if not cancelled:
            self.move(p,touch)
        self.held=None
        if name=='reel':
            self.reel.land(p,self.dragging,cancelled)
            return
        if cancelled:
            if name=='range':
                self.state['power']=self.initial
            return
        if name in TABS:
            x,y,w,h=RECT[name]
            n=TABS[name]
            if abs(p[1]-y-h*.5)>48.:
                return
            selected=int(clamp(self.goal+.5 if self.dragging else (p[0]-x-4.)/(w-8.)*n,0,n-1))
            if name=='nav':
                self.goto(selected)
            elif name=='style':
                self.state['style']=selected
            else:
                setattr(self,name,selected)
        elif name=='hold':
            fling=self.goal>.5 and self.elapsed-self.last_move<.08 and self.velocity>=600.
            if self.gripped and (self.goal>=.90 or fling) and abs(p[1]-398.)<=35.:
                self.record()
        elif name=='slides':
            dx=p[0]-self.start[0]
            flick=self.elapsed-self.last_move<.12 and abs(self.velocity)>380.
            if abs(dx)>66. or flick:
                self.set_photo(self.photo+(-1 if dx>0. else 1))
            elif not self.dragging:
                if p[0]<86. or p[0]>446.:
                    self.set_photo(self.photo+(1 if p[0]>446. else -1))
                else:
                    self.playing=not self.playing
        elif name=='live' and self.dragging:
            self.set_live(self.goal>=.5)
        elif name==self.hit(p):
            return self.activate(name,p)

    def activate(self,name,p):
        if self.popup:
            self.choose(name)
            return
        if not name:
            return
        if name.startswith('dismiss'):
            self.toasts.pop(int(name[-1]))
        elif name in ('exit','clock','studio'):
            return 'close' if name=='exit' else name
        elif name in ('card','badge','live'):
            self.set_live(not self.live)
        elif name in ('star','dial'):
            self.state[name]=not self.state[name]
            if name=='star':
                self.notify(FAV if self.state[name] else UNFAV)
        elif name=='snap':
            self.record()
        elif name=='restore':
            self.state=dict(STYLE)
            self.set_live(True)
            self.notify(RESTORED)
        elif name in DELTAS:
            self.count=int(clamp(self.count+DELTAS[name],0,9999)) if DELTAS[name] else 0
        elif name=='group':
            self.goto(3,'number')
        elif name=='save' and self.saving<=0.:
            return 'save'
        elif name=='input':
            self.pop_input()
        elif name=='search':
            self.edit='search'
            self.pop('results')
        elif name in ('inputclear','searchclear'):
            self.clear_field(name[:-5])
        elif name=='submit':
            self.submit()
        elif name=='now':
            self.reel.reset(locally())
        elif name=='pick':
            self.picked=self.reel.value[:]
            self.notify(DATE)
        elif name=='toast':
            self.notify((INFO,SUCCESS,WARN)[self.kind])
        elif name.startswith('fold'):
            i=int(name[-1])
            if self.fold==i and p[1]>self.fold_bounds(i)[1]+74. and p[0]>802.:
                self.fold=(i+(-1 if p[0]<854. else 1))%3
            else:
                self.fold=-1 if self.fold==i else i
        elif name in ('select','dropdown','popover','menu','dialog'):
            self.pop({'select':'palette','dropdown':'quick','popover':'swatches',
                      'menu':'prefs','dialog':'modal'}[name])
        elif name in ('next','prev'):
            self.set_photo(self.photo+(1 if name=='next' else -1))
        elif name=='play':
            self.playing=not self.playing
        elif name=='dots':
            i=int(clamp((p[0]-231.)/29.5,0,3))
            self.set_photo(self.photo+(i-self.photo+2)%4-2)
        elif name=='sweep':
            self.old_theme=self.state['theme']
            self.turn=0.
            self.toasts=[]

    def step(self,dt,day):
        dt=clamp(dt,0.,.12)
        self.day=day
        self.age=(self.age+dt)%120.
        self.elapsed=getattr(self,'elapsed',0.)+dt
        held=self.held[0] if self.held else None
        active=held if self.dragging else None
        self.press.step(float(held is not None),PRESS,dt)
        self.grow.step(float(self.hover and self.hover==self.active or False),(17.,.57),dt)
        for key,s in self.tab.items():
            dragging=active==key
            target=self.goal if dragging else self.tab_target(key)
            s.step(target,DRAG if dragging else SLIDE,dt)
            self.pressure[key].step(float(held==key or abs(s.x-target)>.06),PRESS,dt)
        self.pressure['range'].step(float(held=='range'),PRESS,dt)
        self.power.step(self.state['power']/150.,(30.,1.),dt)
        self.run.step(self.goal if active=='live' else float(self.live),DRAG if active=='live' else (17.,.7),dt)
        self.pressure['live'].step(float(held=='live' or abs(float(self.live)-self.run.x)>.05),PRESS,dt)
        self.dial.step(float(self.state['dial']),PRESS,dt)
        grab=held=='hold' and self.gripped
        self.slide.step(self.goal if grab else float(self.confirmed>0.),(49.,.97) if grab else (16.,.74),dt)
        self.pressure['hold'].step(float(grab),PRESS,dt)
        self.badge_speed+=( (3.5 if self.hover in ('card','badge') else 1.)-self.badge_speed)*min(1.,dt*4.8)
        self.badge=(self.badge+dt*.4*self.badge_speed)%1.
        merged=(held in ('save','sweep') or self.saving>0. or self.turn>=0.)
        self.drop.step(0. if merged else 1.,(13.,.7) if merged else (5.,.72),dt)
        for key in ('saving','confirmed','flash','shake'):
            setattr(self,key,max(0.,getattr(self,key)-dt))
        for i,s in enumerate(self.folds):
            s.step(float(i==self.fold),(19.,.85),dt)
        for i,s in enumerate(self.clear):
            s.step(float(bool((self.query,self.label)[i])),(18.,.72),dt)
        self.bloom.step(float(bool(self.popup)),(21.,.76),dt)
        self.sub.step(float(self.popup=='submenu'),(22.,.77),dt)
        if not self.popup and self.bloom.x<=.002:
            self.surface=None
        for item in self.toasts:
            item[1]+=dt
        self.toasts=[v for v in self.toasts if v[1]<2.75]
        if self.page==1:
            self.reel.step(dt)
        if self.page==3 and self.playing and held!='slides' and self.turn<0.:
            self.timer+=dt/5.
            if self.timer>=1.:
                self.set_photo(self.photo+1)
        self.carousel.step(self.goal if held=='slides' else self.photo,DRAG if held=='slides' else (13.,.78),dt)
        if abs(self.photo)>32 and self.carousel.x==self.photo and held!='slides':
            self.photo%=4
            self.carousel=Spring(self.photo)
        self.counter.step(self.count,(18.,.92),dt)
        if abs(self.count-self.counter.x)<.005:
            self.counter=Spring(self.count)
        if self.turn>=0.:
            self.turn+=dt/1.23
            if self.turn>=.48:
                self.state['theme']=(self.old_theme+1)%4
            if self.turn>=1.:
                self.turn=-1.

    def vectors(self,frame,dimension):
        # Every effect has three usable vec4s. Integer words never exceed 24 bits.
        mode=self.page+4*self.state['theme']
        flags=(int(self.live)+2*int(self.state['dial'])+4*int(self.state['star'])
               +8*int(self.saving>0.)+16*int(self.confirmed>0.)+32*int(self.playing))
        highlighted=self.reveal if self.flash>0. and not self.held else None
        aid=ID.get(self.active,0)
        hid=ID.get(self.hover,0)
        word=float(mode+16*hid+2048*aid+262144*flags)
        nav=position_pair(self.nav.x,self.pressure['nav'].x)
        touch=pair((self.pointer[0]+32.)*4.,(self.pointer[1]+32.)*6.)
        tune=[nav,unit(self.grow.x,self.press.x),touch,self.age]
        ctx=float(hint(highlighted or self.hover)+32*ID.get(highlighted,0)
                  +4096*int(self.flash*1000.))
        text=[nav,ctx,self.age,self.badge]
        if self.page==0:
            style=position_pair(self.style.x,self.pressure['style'].x)
            power=unit(self.power.x,self.pressure['range'].x)
            # Switch, tick and confirmation lens can travel independently.
            data=[style,power,unit(self.run.x,self.pressure['live'].x),unit(self.slide.x,self.drop.x)]
            tune[3]=unit(self.dial.x,self.pressure['hold'].x)
            day=self.day if self.live else self.frozen
            text[2]=float(int(day*1440.)+2048*int(clamp(dimension,0,3))
                          +8192*(1+int(self.recorded*1440.) if self.recorded is not None else 0))
            ink=[style,power,unit(self.slide.x,self.drop.x),self.counter.x]
        elif self.page==1:
            err=math.sin(72.*self.shake)*6.*max(0.,(self.shake-2.12)/.48)
            focus=float(int(self.edit=='search')+2*int(self.edit=='input')+4*int(bool(self.query))
                        +8*int(bool(self.label))+16*int(self.shake>0.)+32*int(self.picked==self.reel.value))
            data=[unit(self.clear[0].x,self.clear[1].x),focus,err,float(self.reel.active if self.reel.active is not None else -1)]
            text[2:]=[focus,err]
            ink=self.reel.vectors()
        elif self.page==2:
            ink=data=[position_pair(self.tab['kind'].x,self.pressure['kind'].x)]+[v.x for v in self.folds]
        else:
            ink=data=[position_pair(self.tab['direction'].x,self.pressure['direction'].x),
                      self.carousel.x,self.counter.x,unit(self.timer,self.drop.x)]
            text[3]=float(self.photo%4+4*int(bool(self.title)))
        pop=self.surface
        selected={'cancel':1,'confirm':2,'row0':3,'row1':4,'row2':5,'row3':6,'sub':6,
                  'radio0':7,'radio1':8,'radio2':9,'prevResults':10,'moreResults':11}.get(self.popup_hover,0)
        opt=self.state['style']+4*int(self.muted)+8*int(self.saved is not None)
        code=float(POPCODE.get(pop,0)+8*selected+128*opt+2048*self.direction+8192*self.old_theme)
        rows=0
        if pop=='results':
            rows=sum((n+1)*32**i for i,n in enumerate(self.results[self.offset:self.offset+4]))
        popup=[code,max(0.,self.bloom.x),float(rows),float(self.offset+32*len(self.results)) if pop=='results' else max(0.,self.sub.x)]
        notes=[float(item[0]+32*int(item[1]*1000.)) for item in self.toasts]
        notes+=[0.]*(3-len(notes))+[self.turn]
        return {'lg_gallery':{'frame':frame+[word],'tune':tune,'data':data},
                'lg_caption':{'frame':frame+[word],'tune':text,'data':ink},
                'lg_overlay':{'frame':frame+[word],'tune':popup,'data':notes}}

