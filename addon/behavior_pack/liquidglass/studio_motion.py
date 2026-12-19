# -*- coding: utf-8 -*-
"""Motion for exhibition 2 only. Design constants from the MIT liquid-glass kit."""
from __future__ import division
import math

from liquidglass.model import Spring, clamp
from liquidglass.gallery import days

DISTANCES=('84','521','214','2480')
AXES=(-74.,-44.,-11.,23.,49.,77.)


def nearest(x,centres):
    return min(range(len(centres)),key=lambda i:abs(x-centres[i]))


def ease(t,x1=.35,y1=-.02,x2=.43,y2=1.):
    """Invert the time axis of a CSS timing function."""
    if t<=0. or t>=1.:
        return clamp(t,0.,1.)
    lo,hi=0.,1.
    for _ in range(15):
        r=(lo+hi)*.5
        a=3.*r*(1.-r)*(1.-r)
        b=3.*r*r*(1.-r)
        c=r*r*r
        if a*x1+b*x2+c<t:
            lo=r
        else:
            hi=r
    return a*y1+b*y2+c


def spring_at(t,omega,zeta):
    s=Spring()
    s.step(1.,(omega,zeta),max(0.,t))
    return s.x


class Column(object):
    """One independently timed drum in glass-counter.tsx, right-aligned on retarget."""
    def __init__(self,digit,index,was=None,direction=1):
        self.digit=digit
        self.carried=was is not None and not was.done
        self.pos=self.start=(was.pos%10. if was else 0.)
        self.time=0. if self.carried else -.09*index
        self.direction=direction
        self.total=((digit-self.start)*direction)%10.
        if self.carried and self.total>9.5:
            self.total=10.-self.total
            self.direction=-direction
        self.done=was is None or (not self.carried and self.total==0)
        self.land=None
        self.spread=1. if self.carried else 0.
        if was is None:
            self.pos=float(digit)

    def step(self,dt):
        if self.done:
            return
        self.time+=dt
        t=self.time
        if t<=0.:
            return
        share=min(1.,t/(.13*self.total)) if self.total else 1.
        left=self.total*(1.-(share if self.carried else ease(share)))
        self.pos=self.start+self.direction*(self.total-left)
        self.spread=1. if self.carried else min(1.,t/.12)
        if self.land is None and left<.6:
            self.land=t
        if self.land is not None:
            since=t-self.land
            if since>.1:
                self.spread=max(0.,1.-(since-.1)/.2)
            if since>=.84:
                self.pos=float(self.digit)
                self.done=True

    def pack(self):
        # 11/5/8 bits: fractional row, motion blur, time since deceleration.
        land=255 if self.done else (0 if self.land is None else 1+int(min(.84,self.time-self.land)*300.))
        return float(int(round((self.pos%10.)*200.))+2048*int(round(self.spread*31.))+65536*land)


class Counter(object):
    def __init__(self,digits):
        self.digits=digits
        self.cols=[Column(int(d),i) for i,d in enumerate(digits)]

    def change(self,digits,follow=False):
        if self.digits==digits:
            return
        direction=-1 if follow and int(digits)<int(self.digits) else 1
        cols=[]
        for i,ch in enumerate(digits):
            j=i-len(digits)+len(self.cols)
            was=self.cols[j] if j>=0 else None
            if was and not was.done and was.digit==int(ch) and was.time>=0.:
                cols.append(was)
            else:
                cols.append(Column(int(ch),i,was or Column(0,0),direction))
        self.cols,self.digits=cols,digits

    def step(self,dt):
        for c in self.cols:
            c.step(dt)

    def vectors(self):
        return [c.pack() for c in self.cols]+[0.]*(4-len(self.cols))


class ListMotion(object):
    """GlassToaster animates the stack with a 450 ms CSS transition."""
    def __init__(self):
        self.x=self.goal=self.origin=0.
        self.elapsed=.45

    def step(self,target,dt):
        if target!=self.goal:
            self.goal,self.origin,self.elapsed=target,self.x,0.
        if self.elapsed<.45:
            self.elapsed+=dt
            self.x=self.origin+(self.goal-self.origin)*ease(self.elapsed/.45,.22,1.,.36,1.)


class Notice(object):
    """An arrival is delayed until the gather. Depth follows the toast above."""
    def __init__(self,kind):
        self.kind=kind
        self.age=0.
        self.depth=ListMotion()
        self.ink=1.

    def advance(self,dt,depth,paused,expanded):
        if self.age<.9 or self.age>=5. or not paused:
            self.age+=dt
        if self.age<5.:
            self.depth.step(depth,dt)
            if expanded or depth==0:
                self.ink=min(1.,self.ink+dt/.2)
            elif self.depth.elapsed>.3:
                self.ink=max(0.,self.ink-dt/.2)
        return self.age<5.08

    def rect(self,expanded):
        scale=(.8+.2*spring_at(max(0.,self.age-.275),16.,.6))
        scale*=1.-(1.-expanded)*self.depth.x*.05
        y=-96.6+36.7*expanded+self.depth.x*(8.+(54.5-8.)*expanded)
        return 119.,y,244.7*scale,47.6*scale

    def vector(self):
        # 2 kind, 13 age (milliseconds), 9 fractional stack depth.
        return float(self.kind+4*int(round(self.age*1000.))+32768*int(clamp(round(self.depth.x*200.),0,511)))


class Drum(object):
    """Six wheels, with the last 60ms of the gesture measured in preview pixels."""
    pitch=42.*.68
    def __init__(self):
        self.value=[12,20,2026,9,0,0]
        self.offset=[Spring(x) for x in (-6.,-7.,-8.,-9.,-10.,1.)]
        self.delay=[.12+.07*i for i in range(6)]
        self.glide=[3.]*6
        self.pace=[(12.75,1.)]*6
        self.active=None
        self.picked=-1
        self.samples=[]
        self.label=0.
        self.dirty=False

    def limit(self,i):
        return (12,days(self.value[2],self.value[0]),2099,12,11,1)[i]

    def to(self,i,v):
        lo=(1,1,1970,1,0,0)[i]
        upper=self.limit(i)
        if i in (2,5):
            return int(clamp(v,lo,upper))
        return int((v-lo)%(upper-lo+1)+lo)

    def set(self,i,v,mode='wheel'):
        self.dirty=True
        old=self.value[i]
        self.value[i]=self.to(i,v)
        self.offset[i].x+=old-(self.value[i] if i in (2,5) else v)
        self.delay[i]=self.glide[i]=0.
        self.pace[i]=(52.5,1.) if mode=='wheel' else (17.5,1.)
        self.picked=-1
        if i in (0,2) and self.value[1]>self.limit(1):
            self.value[1]=self.limit(1)
            self.offset[1]=Spring()

    def preset(self,index):
        target=([12,19,2026,11,0,0],[12,20,2026,9,0,0],[12,21,2026,9,0,0])[index]
        order=0
        for i,v in enumerate(target):
            if v==self.value[i] and abs(self.offset[i].x)<.002:
                continue
            gap=self.value[i]-v
            if i not in (2,5):
                count=self.limit(i)+(1 if i==4 else 0)
                gap=(gap+count*.5)%count-count*.5
            self.offset[i]=Spring(self.offset[i].x+gap)
            self.delay[i]=.07*order
            self.glide[i]=0.
            self.pace[i]=(12.75,1.)
            order+=1
        self.value=target
        self.picked=index
        # The demo controller sets the caption on the press. A dragged
        # wheel commits later, once its inertial motion has settled.
        self.schedule()

    def start(self,x):
        self.active=i=nearest(x,AXES)
        self.original=self.value[:]
        self.anchor=self.value[i]+self.offset[i].x
        self.elapsed=0.
        self.last=0.
        self.samples=[(0.,0.)]
        self.delay[i]=self.glide[i]=0.
        self.offset[i].v=0.

    def drag(self,dy):
        i=self.active
        if abs(self.last-dy)>.0001:
            self.samples.append((self.elapsed,dy))
            self.samples=self.samples[-8:]
            self.last=dy
        raw=self.anchor-dy/self.pitch
        if i in (2,5):
            edge=clamp(raw,1970 if i==2 else 0,self.limit(i))
            d=raw-edge
            raw=edge+d*.5/(1.+abs(d)/6.)
        self.offset[i].x=raw-self.value[i]

    def release(self,y,dragged,cancel):
        i=self.active
        self.active=None
        if cancel:
            self.value=self.original
            self.offset[i]=Spring()
            return
        raw=self.value[i]+self.offset[i].x
        if not dragged:
            angle=math.asin(clamp((y+31.)/(3.36*36.*.68),-1.,1.))
            self.set(i,int(math.floor(raw+angle/math.radians(20.)+.5)),'settle')
            return
        samples=[s for s in self.samples if self.elapsed-s[0]<.06]
        span=(samples[-1][0]-samples[0][0]) if samples else 0.
        speed=(samples[0][1]-samples[-1][1])/self.pitch/span if span>.004 else 0.
        past=i in (2,5) and (raw<(1970 if i==2 else 0) or raw>self.limit(i))
        if past or abs(speed)<=.5:
            speed=0.
        target=int(math.floor(raw+speed/3.+.5))
        self.set(i,target,'settle')
        left=-self.offset[i].x
        rate=speed/left if abs(left)>.0001 else 0.
        self.offset[i].v=speed
        if 1.<rate<8.:
            self.glide[i]=rate

    def step(self,dt):
        if self.active is not None:
            self.elapsed+=dt
        for i,o in enumerate(self.offset):
            if i==self.active:
                continue
            delta=max(0.,dt-self.delay[i])
            self.delay[i]=max(0.,self.delay[i]-dt)
            if delta<=0.:
                continue
            if self.glide[i]:
                o.x*=math.exp(-self.glide[i]*delta)
                o.v=-self.glide[i]*o.x
                if abs(o.x)<.002:
                    o.x=o.v=self.glide[i]=0.
            else:
                o.step(0.,self.pace[i],delta)

        if self.dirty and self.active is None and all(abs(o.x)<.03 for o in self.offset):
            self.schedule()

    def schedule(self):
        self.dirty=False
        m,d,y,h,t,pm=self.value
        year=y-int(m<3)
        weekday=(year+year//4-year//100+year//400+(0,3,2,5,0,3,5,1,4,6,2,4)[m-1]+d)%7
        self.label=float(m+16*(d+32*(weekday+8*(h+16*(t+16*pm)))))

    def vectors(self):
        # Send the visible row and its fractional rotation. A long fling or
        # the initial 10-row glide is not limited by an 8-bit offset.
        rows=[]
        frac=[]
        for i,o in enumerate(self.offset):
            whole=int(math.floor(o.x+.5))
            row=self.to(i,self.value[i]+whole)
            dx=o.x-(row-self.value[i] if i in (2,5) else whole)
            rows.append(row)
            mag=abs(dx)
            level=96.*mag if mag<=1. else 96.+(mag-1.)*15.
            frac.append(int(clamp(128.+math.copysign(level,dx)+.5,0.,255.)))
        m,d,y,h,t,pm=rows
        whole=m+16*(d+32*(y-1970+256*(self.limit(1)-28)))
        clock=h+16*(t+16*pm)+512*(self.picked+1)
        return [float(whole),float(clock),float(frac[0]+256*frac[1]+65536*frac[2]),
                float(frac[3]+256*frac[4]+65536*frac[5])]

