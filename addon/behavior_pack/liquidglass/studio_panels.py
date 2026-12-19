# -*- coding: utf-8 -*-
"""Exhibition 2 only. One geometry for animated glass, text and pointer picking."""
from __future__ import division
import math
import re
from liquidglass.model import Spring, clamp, pair
from liquidglass.gallery import unit
from liquidglass.studio_motion import ease

# Downward menus use the full card as their overlay. Their triggers stay
# anchored to the same point and no row is clipped at the caption strip.
MENU={2:(61.8,77.8,119.5,4),8:(0.,93.,174.,4),
      13:(0.,96.8,119.5,5),14:(0.,0.,119.5,4),17:(0.,0.,195.6,3)}
HEIGHT={2:122.9,8:116.,13:150.1,14:122.9,17:169.5}
ROWS={2:(-43.8,-16.7,10.5,43.8),8:(-40.5,-13.5,13.5,40.5),
      13:(-57.4,-30.2,-3.1,24.1,57.4),14:(-44.7,-17.8,9.2,42.2),17:(-.6,30.6,61.9)}
FOLD_W=(103.,87.2,86.6,89.8,78.3)
FOLD_H=(86.9,70.6,70.6,70.6,70.6)
SUB=(125.,142.6,119.5,91.)
REMINDER_WIDTH=(98.4,90.4,100.8,134.0)
# glass-dialog.tsx linear() samples, 30 ms apart. The pane overshoots
# while its backdrop follows a separate, monotonic opacity transition.
DIALOG_SCALE=(0.,.094,.303,.54,.752,.914,1.02,1.076,1.094,1.089,1.07,
              1.048,1.027,1.011,1.,.993,.991,.991,.993,.995,1.)


def menu_row(page,i):
    x,y,w,n=MENU[page]
    return x,y+ROWS[page][i]


def smooth(a,b,t):
    u=clamp((t-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)


def axis(start,end,w0,w1,edge,size):
    # The far edge gets there first. The near edge catches up as the
    # surface expands, leaving the trigger as a round drop.
    dh=.5*(w1-w0)
    f=clamp(abs(end-start)/max(abs(dh),1.),0.,1.)
    q=edge+(size-edge)*f
    mid=start+(end-start)*edge+math.copysign(f,end-start)*dh*(edge-q)
    return mid,max(w0+2.*dh*q,1.)


class SelectMotion(object):
    """GlassSelect keeps a bridge until the two facing edges separate.

    The source rewinds its own opening at 26/11 speed. Sample that spring
    solution once on demand so a slow game tick can't skip the short attach
    phase, and opening during a rewind doesn't start with a jump.
    """
    rate=144
    path=None

    @classmethod
    def prepare(cls):
        panel,bridge,recoil=Spring(),Spring(),Spring()
        dt=1./cls.rate
        states=[(0.,0.,0.,0.)]
        revealed=0.
        pushed=joined=snapped=False
        cls.settled=None
        for tick in range(1,6*cls.rate+1):
            panel.step(1.,(11.,1.),dt)
            attach=panel.x<.1
            bridge.step(float(attach),(28. if attach else (16. if snapped else 5.6),1.),dt)
            if not pushed and panel.x>.02:
                pushed=True
                recoil.v+=.5
            b=clamp(bridge.x,0.,1.1)
            # CSS pixels, relative to the anchor's lower edge. The centre
            # of the smooth union opens up once softness falls below 2*gap.
            far=-1.+185.*panel.x
            near=-6.+(18.-11.*b)*smooth(0.,.3,panel.x)
            gap=near-7.*b*smooth(0.,.6,panel.x)+2.*recoil.x
            connected=50.*b*smooth(0.,90.,far)>2.*max(0.,gap)
            if joined and not connected and not snapped:
                snapped=True
                recoil.v+=1.
            joined=connected
            recoil.step(0.,(4./math.sqrt(6.),.999),dt)
            if abs(recoil.x)<.006 and abs(recoil.v)<.02:
                recoil.x=recoil.v=0.
            if panel.x>.85:
                revealed=min(.46,revealed+dt)
            states.append((panel.x,b,round(recoil.x*128.)/128.,revealed))
            if cls.settled is None and panel.x>=.995 and b<=.02 and revealed>=.46:
                cls.settled=float(tick)
            if panel.x==1. and not bridge.x and not recoil.x:
                break
        cls.path=tuple(states)

    def __init__(self):
        self.phase=self.bridge=self.recoil=self.reveal=self.ink=0.

    def step(self,opening,age,layer,dt):
        if not opening and self.phase<=0.:
            return
        if self.path is None:
            self.prepare()
        if opening:
            advance=min(dt,max(0.,age-.016))
            self.phase=min(len(self.path)-1.,self.phase+advance*self.rate)
            self.ink=1. if self.phase>0. else 0.
        else:
            advance=min(dt,max(0.,age-.014))
            self.phase=max(0.,min(self.phase,self.settled)-advance*self.rate*26./11.)
            self.ink=max(0.,self.ink-advance/.07) if self.phase>0. else 0.
        index=min(int(self.phase),len(self.path)-2)
        u=self.phase-index
        a,b=self.path[index:index+2]
        layer.x,self.bridge,self.recoil,self.reveal=[x+(y-x)*u for x,y in zip(a,b)]


class Sheet(object):
    def __init__(self):
        self.along,self.across,self.height,self.width=Spring(),Spring(),Spring(),Spring()
        self.quiet,self.drop=Spring(),Spring()
        self.goal=False
        self.age=self.ink=0.
        self.letters=1.
        self.throw=Spring()
        self.child=False
        self.sub_age=self.sub_from=0.
        self.previous=(0.,0.,0.)
        self.select=SelectMotion()

    def open_by_key(self,page):
        # glass-popup.tsx uses the settled frame for keyboard navigation.
        self.goal=True
        self.age=self.ink=1.
        self.letters=0.
        for axis in (self.along,self.across,self.height,self.width,self.quiet,self.drop):
            axis.x,axis.v=1.,0.
        if page==8:
            if self.select.path is None:
                self.select.prepare()
            self.select.phase=len(self.select.path)-1.
            self.select.reveal,self.select.ink=.46,1.

    def submenu(self,shown,sub,dt):
        # A separate paper surface fades at the edge of the parent row.
        if shown!=self.child:
            self.child=shown
            self.sub_from=sub.x
            self.sub_age=0.
        self.sub_age+=dt
        k=ease(self.sub_age/(.15 if shown else .1),.23,1.,.32,1.)
        sub.x=self.sub_from+(float(shown)-self.sub_from)*k

    def step(self,page,opening,layer,dt):
        if opening!=self.goal:
            self.goal=opening
            self.age=0.
            if page==16:
                self.previous=layer.x,self.along.x,self.quiet.x
            elif page in (14,17):
                if opening and layer.x>.02:
                    self.age=.216
                elif opening:
                    self.throw.v=1.
                else:
                    self.letters=0.
        self.age+=dt
        t=float(opening)
        if page in (2,13):
            # The menu's leading edges and size have their own springs on
            # the way out. On the way back all four share the close spring.
            back=(2.*math.pi/.56,.9)
            advance=dt if opening else min(dt,max(0.,self.age-.014))
            layer.step(t,(2.*math.pi/.94,.82) if opening else back,advance)
            for motion,duration,bounce in ((self.along,.43,.47),(self.across,.54,.28),
                                           (self.height,.33,0.),(self.width,.58,.2)):
                motion.step(t,(2.*math.pi/duration,1.-bounce) if opening else back,advance)
            follows=smooth(.30,.70,layer.x)
            self.ink=follows if opening else min(follows,max(0.,self.ink-advance/.12))
            if not opening and layer.x<=.012 and abs(layer.v)<=.15:
                for motion in (self.along,self.across,self.height,self.width,layer):
                    motion.x=motion.v=0.
        elif page==8:
            self.select.step(opening,self.age,layer,dt)
        elif page in (14,17):
            # The host first takes the throw. Its width, height and corners
            # settle independently, after .1, .1 and .2 seconds.
            wait=max(0.,min(dt,self.age-(.116 if opening else .016)))
            back=(14.,1.)
            self.throw.step(0.,(17.5/math.sqrt(8.),.6) if opening else back,
                            min(dt,max(0.,self.age-.016)))
            layer.step(t,(30.,1.) if opening else back,wait)
            self.across.step(t,(16.,.58) if opening else back,wait)
            self.quiet.step(t,(12.,1.) if opening else back,wait)
            fall=max(0.,min(dt,self.age-.216)) if opening else wait
            self.drop.step(t,(9.,1.) if opening else back,fall)
            follows=smooth(0.,.75,self.quiet.x)
            self.ink=follows if opening else min(follows,max(0.,self.ink-wait/.12))
            if opening:
                self.letters=1.-smooth(.016,.051,self.age)
            elif layer.x<.004:
                self.letters=min(1.,self.letters+dt)
        elif page==16:
            opacity,scale,dim=self.previous
            if opening:
                t=max(0.,self.age-.044)
                k=ease(t/.20,0.,0.,.58,1.)
                layer.x=opacity+(1.-opacity)*k
                self.quiet.x=dim+(1.-dim)*ease((self.age-.031)/.2,0.,0.,.2,1.)
                p=min(20.,t/.03)
                j=min(19,int(p))
                size=DIALOG_SCALE[j]+(DIALOG_SCALE[j+1]-DIALOG_SCALE[j])*(p-j)
                self.along.x=scale+(1.-scale)*size
            else:
                t=max(0.,self.age-.025)
                k=ease(t/.15,.23,1.,.32,1.)
                layer.x=opacity*(1.-k)
                self.quiet.x=dim*(1.-ease(t/.15,0.,0.,.2,1.))
                self.along.x=scale+(.625-scale)*k if t<.15 and opacity>0. else 0.
        else:
            layer.step(t,(19.,.82),dt)

    def trigger_y(self,page,opened):
        if page==8:
            return 9.5
        return 0.

    def geometry(self,page,opened,group_x=106.7,choice=-1):
        x,y,w,n=MENU[page]
        h=HEIGHT[page]
        k=clamp(opened,0.,1.)
        if page in (2,13):
            if page==2:
                x+=group_x-106.7
            cx,width=axis(group_x if page==2 else 0.,x,32.6,w,self.across.x,self.width.x)
            cy,height=axis(0.,y,27.2 if page==2 else 32.6,h,self.along.x,self.height.x)
            corner=16.
            cap=.5*min(width,height)
            r=cap+(corner-cap)*smooth(.55,.85,k)
        elif page==8:
            edge=self.trigger_y(page,k)+16.3
            b=self.select.bridge
            near=edge-4.08+(12.24-7.48*b)*smooth(0.,.3,k)
            far=edge-.68+(h+8.84)*k
            width=w*(.6+.4*k)*(1.-.012*self.select.recoil)
            height=max(.68,abs(far-near))
            cy=.5*(near+far)
            cx=0.
            r=min(height*.5,16.32*(1.+.8*b))
        else:
            reach=self.across.x
            width=88.6 if page==14 else REMINDER_WIDTH[choice+1]
            width+=(w-width)*reach
            height=32.6+(h-32.6)*k
            cx=0.
            cy=(1. if page==17 else -1.)*(40.8*max(0.,k-self.drop.x)-54.4*self.throw.x*(1.-k))
            cy=clamp(cy,-129.+height*.5,129.-height*.5)
            r=.5*min(height,width)
            r+=(16.32-r)*smooth(.3,1.,self.quiet.x)
        return cx,cy,width,height,r

    def data(self,page,opened,first,other,choice,cursor,tune):
        x,y,w,h,r=self.geometry(page,opened,106.7+18.*first+23.*other,choice)
        tune[2]=pair(2048.+x*8.,2048.+y*8.)
        # Up to 24 bits: 6 cursor, 5 selection, 12 for corner radius.
        code=cursor+64*(choice+1+32*int(clamp(round(32.*r),0,4095)))
        if page==2:
            tune[3]=unit(opened,self.ink)
        elif page==8:
            tune[3]=unit(opened,self.select.ink)
            first=unit(self.select.bridge,self.select.recoil)
            other=max(0.,self.select.reveal-.022)
        else:
            first=REMINDER_WIDTH[choice+1] if page==17 else self.trigger_y(page,opened)
            other=self.ink
            if page in (14,17):
                other=unit(self.ink,self.quiet.x)
                tune[3]=unit(opened,self.letters)
        return [first,other,pair(w*12.,h*12.),float(code)]


class Folds(object):
    def __init__(self):
        self.values=[0.]*5
        # Negative values show a title; positive values show the paragraph.
        # Both fade through zero independently of the size transition.
        self.ink=[-1.]*5
        self.target=-1
        self.age=1.

    def step(self,choice,dt):
        if self.target!=choice:
            self.target=choice
            self.age=0.
            self.origin=self.values[:]
            self.letters=self.ink[:]
        if self.age>=.56:
            return
        self.age+=dt
        k=ease((self.age-.012)/.45,.645,.045,.355,1.)
        self.values=[x+(float(i==choice)-x)*k for i,x in enumerate(self.origin)]
        fade=1.-ease(self.age/.15,.23,1.,.32,1.)
        title=ease((self.age-.20)/.30,.23,1.,.32,1.)
        body=ease((self.age-.15)/.40,.23,1.,.32,1.)
        for i,old in enumerate(self.letters):
            if i==choice:
                self.ink[i]=old*fade if old<0. and self.age<.15 else max(0.,old)+(1.-max(0.,old))*body
            else:
                self.ink[i]=old*fade if old>0. and self.age<.15 else min(0.,old)-(1.+min(0.,old))*title

    def bounds(self,i):
        k=self.values[i]
        extra=[(h-38.)*value for h,value in zip(FOLD_H,self.values)]
        height=38.+extra[i]
        width=FOLD_W[i]+(271.7-FOLD_W[i])*k
        y=(i-2)*46.2+sum(extra[:i])+.5*(extra[i]-sum(extra))
        return (-144.+.5*width,y,width,height)

    def data(self,choice,tune,opened):
        a,b,c,d,e=self.values
        # Three signed 7-bit opacity values and a 3-bit selection fit the
        # mantissa. Keep the pointer channel available for the glass lights.
        bits=choice+1
        for i,v in enumerate(self.ink[:3]):
            bits+=(63+int(round(63.*v)))<<(3+7*i)
        tune[3]=unit(opened,.5+.5*self.ink[4])
        return [unit(a,b),unit(c,d),unit(e,.5+.5*self.ink[3]),float(bits)]


def layer_of(index):
    return 0 if index<6 else (1 if index<12 else (2 if index<16 else 3))


LAYER_WIDTH=(46.5,45.5,54.,57.)
KEYWORDS={0:'hijri',3:'salah adhan',4:'compass kaaba',5:'mushaf',
          16:'create write',17:'charity donate',18:'silence quiet',19:'dark'}


def ranked(samples,query):
    # The demo's word-prefix ranking. Equal scores keep catalogue order.
    def score(i):
        text=samples[i].lower()
        if text.startswith(query):
            return 5
        if any(word.startswith(query) for word in re.split(r'[\s\-_./]+',text)):
            return 4
        if query in text:
            return 3
        return 2 if query in KEYWORDS.get(i,'') else 0
    return [i for rank,i in sorted((-score(i),i) for i in range(len(samples))) if rank]


class SearchPreview(object):
    """The sample list is local. The original Files example joins 500 ms later."""
    def __init__(self):
        self.age=self.waited=self.cool=0.
        self.height=Spring(32.6)
        self.anchor=Spring()
        self.body=Spring()
        self.drops=[Spring() for _ in range(4)]
        self.filter=-1
        self.opened=-1
        self.mask=0
        self.result=[]
        self.items=[]

    def reset(self):
        self.age=self.waited=0.
        self.opened=-1
        if self.body.x>.12:
            self.cool=.091

    def update(self,view,dt):
        self.age+=dt
        self.cool=max(0.,self.cool-dt)
        focused=view.edit or view.hover==1 or 38<=view.hover<42
        self.waited=self.waited+dt if focused and not view.text and self.filter<0 else 0.
        apart=self.waited>=2.
        advance=max(0.,min(dt,self.waited-2.)) if apart else dt
        self.body.step(float(apart),(9.,.6) if apart else (31.46,1.),advance)
        for i,drop in enumerate(self.drops):
            # BUD.wait, lead and stagger are measured from the body's retreat.
            delay=2.117+(.05+.02*(i-1) if i else 0.)
            out=self.waited>delay
            drop.step(float(out),(10.8,.75) if out else (31.46,1.),min(dt,self.waited-delay) if out else dt)
        pending=self.age<.5 and self.filter in (-1,1)
        if view.popup:
            self.result=[i for i in view.matches if (self.filter<0 or self.filter==layer_of(i))
                         and not (pending and layer_of(i)==1)]
            view.first=min(view.first,max(0,len(self.result)-3))
            self.items=self.result[view.first:view.first+3]
            self.mask=0 if self.filter>=0 else sum(2**i for i in set(layer_of(j) for j in self.result))
            if self.mask in (1,2,4,8):
                self.mask=0
        growing=view.popup and (self.items or not pending) and self.cool<=0.
        extra=0.
        if growing:
            extra=8.84+sum(self.row_height(i) for i in self.items) if self.items else 44.88
            if self.mask:
                extra+=25.84
        y=min(0.,121.5-16.3-extra)
        opts=(math.sqrt(586./7.),1.) if growing else (math.sqrt(307./4.),1.)
        if growing and self.height.x>33. and abs(self.height.v)<.34:
            self.height.x,self.height.v=32.6+extra,0.
            self.anchor.x,self.anchor.v=y,0.
        else:
            self.height.step(32.6+extra,opts,dt)
            self.anchor.step(y,opts,dt)
        view.open.step(float(bool(growing)),opts,dt)

    def field(self):
        inset=LAYER_WIDTH[self.filter]+6.8 if self.filter>=0 else 0.
        width=max(28.,242.-152.32*self.body.x-inset)
        return (-121.+.5*width+inset,self.anchor.x,width,30.)

    def drop_x(self,i):
        return 21.46+i*19.04*(1.+min(1.06,self.drops[i].x))

    def chips(self):
        x=-143.5
        for layer,width in enumerate(LAYER_WIDTH):
            if self.mask & (1<<layer):
                yield layer,x+width*.5,width
                x+=width+4.

    def row_height(self,index):
        return 32.64 if 6<=index<16 else 29.92

    def rows(self):
        top=21.08+(25.84 if self.mask else 0.)
        for i,index in enumerate(self.items):
            height=self.row_height(index)
            yield i,top+.5*height,height
            top+=height

    def target(self,x,y,view):
        y-=self.anchor.x
        if abs(y)<16.6:
            if self.filter>=0 and -123.<=x<=-123.+LAYER_WIDTH[self.filter]:
                return 38+self.filter
            for i,drop in enumerate(self.drops):
                if drop.x>.50 and self.waited>=2. and abs(x-self.drop_x(i))<16.4:
                    return 38+i
            if -152.<=x<=152.:
                return 37 if (view.text or self.filter>=0) and x>120. else 1
        if view.popup and -151.5<=x<=151.5 and 16.3<y<self.height.x-16.3:
            if abs(y-33.8)<10.:
                for layer,cx,width in self.chips():
                    if abs(x-cx)<width*.5:
                        return 38+layer
            for row,center,height in self.rows():
                if abs(y-center)<=.5*height:
                    return 14+row
            return 0
        return 36 if view.popup or view.edit else 0

    def data(self,view,tune):
        tune[2]=pair(2048.+self.anchor.x*16.,self.height.x*16.)
        tune[3]=unit(view.open.x,self.body.x)
        visible=(self.items+[31]*3)[:3]
        flags=self.mask+16*(self.filter+1+8*(self.opened+1+32*view.cursor))
        return [sum(x*32**i for i,x in enumerate(visible)),flags,
                unit(self.drops[0].x,self.drops[1].x),unit(self.drops[2].x,self.drops[3].x)]
