# -*- coding: utf-8 -*-
"""UI state and motion. Compatible with NetEase's Python 2.7 client and the QA runner."""
from __future__ import division
import math

# All geometry is expressed in the kit's CSS pixels. The effective DPR comes
# from a measured native root, so Windows display scale does not enter the math.
BOUNDS = {
    'card': (0., 0., 352., 156.),
    'tabs': (0., 172., 292., 48.),
    'slider': (0., 232., 352., 48.),
    'close': (304., 172., 48., 48.),
    'reset': (0., 292., 48., 48.),
    'coords': (60., 292., 48., 48.),
    'pin': (120., 292., 232., 48.),
    'gallery': (88., 356., 176., 42.),
}
IDS = {'close': 1, 'reset': 2, 'coords': 3, 'pin': 4, 'card': 5, 'tabs': 6, 'slider': 7, 'gallery': 0, None: 0}
STEP = 284./3.
TRACK = 214.
PRESS = (16., .6)
SLIDE = (14., .75)
DRAG = (40., .999)
RISE = (2.*math.pi/.24, .8)
FADE = (2.*math.pi/.42, 1.)
DEFAULTS = {'style': 0, 'refraction': 100, 'coords': True, 'pinned': False, 'corner': 0}


def clamp(v, lo, hi):
    return min(hi, max(lo, v))


def pair(lo, hi):
    """Two 12-bit fields. Largest word 2**24-1 is exact in binary32."""
    return float(int(clamp(lo+.5,0.,4095.))+4096*int(clamp(hi+.5,0.,4095.)))


def hit(p):
    for name, (x, y, w, h) in BOUNDS.items():
        if x <= p[0] <= x+w and y <= p[1] <= y+h:
            return name
    return None


def clean(data):
    state = dict(DEFAULTS)
    if isinstance(data, dict):
        for key, maximum in [('style', 2), ('refraction', 150), ('corner', 3)]:
            if isinstance(data.get(key), (int, float)) and 0 <= data[key] <= maximum:
                state[key] = int(data[key])
        for key in ('coords','pinned'):
            if data.get(key) in (0,1):
                state[key] = bool(data[key])
    return state


class Spring(object):
    """Closed-form damped spring from engine.ts stepSpring (MIT)."""
    def __init__(self, x=0.):
        self.x = float(x)
        self.v = 0.

    def step(self, target, params, dt):
        if self.x == target and self.v == 0.:
            return
        omega, zeta = params
        d = self.x-target
        if zeta > .9995:
            b = self.v+omega*d
            e = math.exp(-omega*dt)
            self.x = target+(d+b*dt)*e
            self.v = (self.v-omega*b*dt)*e
        else:
            wd = omega*math.sqrt(1.-zeta*zeta)
            b = (self.v+zeta*omega*d)/wd
            e = math.exp(-zeta*omega*dt)
            cs, sn = math.cos(wd*dt), math.sin(wd*dt)
            delta = (d*cs+b*sn)*e
            self.x = target+delta
            self.v = e*wd*(b*cs-d*sn)-zeta*omega*delta
        scale = max(1., abs(target))
        if abs(self.x-target) < .0005*scale and abs(self.v) < .005*scale:
            self.x, self.v = float(target), 0.


class GlassModel(object):
    def __init__(self, options=None):
        self.state = clean(options)
        self.tab = Spring(self.state['style'])
        self.value = Spring(self.state['refraction']/150.)
        self.drop = Spring(1.)
        self.closing = 0.
        self.lens = Spring()
        self.slide = Spring()
        self.stretch = 0.
        self.xgrow, self.ygrow, self.press = Spring(), Spring(), Spring()
        self.glow, self.spread, self.shine = Spring(), Spring(), Spring()
        self.level = 0.
        self.glow_hold = 0.
        self.hover = self.button = self.held = None
        self.start = self.pointer = (176., 78.)
        self.offset = (.5, .5)
        self.dragging = False
        self.result = 0
        self.message = 0.
        self.dirty = False
        self.tab_drag = self.tab.x

    def position(self, width, height, pinned):
        if pinned:
            scale = min(width/1220.,height/770.)
            side = self.state['corner']
            gap = 22.*scale
            x = width-gap-352.*scale if side%2 else gap
            y = height-gap-156.*scale if side>=2 else gap
            return x,y,scale
        # Keep the same apparent size at a given aspect ratio, leaving a drag margin.
        scale = min(width/425., height/513.)
        x = (width-352.*scale)*self.offset[0]
        y = (height-398.*scale)*self.offset[1]
        return x,y,scale

    def set_option(self, key, value):
        if self.state[key] != value:
            self.state[key] = value
            self.dirty = True

    def focus(self, button):
        self.hover = button
        if button is not None and self.button != button and self.held is None:
            self.button = button
            self.xgrow, self.ygrow, self.press = Spring(), Spring(), Spring()
            self.glow, self.spread, self.shine = Spring(), Spring(), Spring()
            self.level = 0.
            self.glow_hold = 0.

    def flash(self):
        if self.glow.x < .08:
            self.spread = Spring()
        self.level = min(max(0.,self.glow.x)+1.,3.)
        self.glow_hold = .2

    def down(self, name, p, touch, size):
        if self.held or self.result in (2,3) or name not in BOUNDS:
            return
        self.focus(name)
        self.held = name, touch
        self.dragging = False
        self.start = self.pointer = p
        self.old_value = self.state['refraction']
        self.old_corner = self.state['corner']
        self.old_offset = self.offset
        self.xy = self.position(size[0],size[1],False)
        self.tab_drag = self.tab.x
        if name == 'slider':
            self.initial = self.state['refraction']/150.
            x = p[0]-68.
            grip = clamp(self.initial*TRACK,16.5,TRACK-16.5)
            if abs(x-grip)>18.5:
                self.initial = clamp(x/TRACK,0.,1.)
                self.set_option('refraction',int(self.initial*150.+.5))
        elif name not in ('tabs','card'):
            self.flash()

    def move(self, p, touch, size):
        if not self.held or self.held[1]!=touch:
            return
        name = self.held[0]
        dx, dy = p[0]-self.start[0], p[1]-self.start[1]
        if dx*dx+dy*dy>9.:
            self.dragging = True
        if name == 'slider':
            self.set_option('refraction', int(.5+150.*clamp(self.initial+dx/TRACK,0.,1.)))
        elif name == 'tabs' and self.dragging:
            self.tab_drag = clamp((p[0]-4.)/STEP-.5,0.,2.)
        elif name == 'card' and self.dragging:
            # p is measured relative to the origin captured at pointer-down.
            x0,y0,s = self.xy
            a = clamp((x0+dx*s)/max(size[0]-352.*s,.01),.04,.96)
            b = clamp((y0+dy*s)/max(size[1]-398.*s,.01),.065,.935)
            self.offset = a,b
            self.set_option('corner',int(a>.5)+2*int(b>.5))

    def release(self, p, touch, size, cancelled=False):
        if not self.held or self.held[1] != touch:
            return
        name = self.held[0]
        if not cancelled:
            self.move(p,touch,size)
        self.held = None
        if cancelled:
            if name=='slider':
                self.set_option('refraction',self.old_value)
            elif name=='card':
                self.set_option('corner',self.old_corner)
                self.offset=self.old_offset
            return
        if name == 'tabs':
            index = int(clamp(self.tab_drag+.5 if self.dragging else (p[0]-4.)/STEP,0.,2.))
            self.set_option('style',index)
        elif name == 'card' and not self.dragging:
            self.set_option('corner',(self.state['corner']+1)%4)
        elif hit(p) == name:
            if name == 'coords':
                self.set_option('coords',not self.state['coords'])
            elif name == 'reset':
                for key in ('style','refraction','coords','corner'):
                    self.set_option(key,DEFAULTS[key])
                self.offset=(.5,.5)
            elif name in ('pin','close','gallery'):
                return name

    def feedback(self, ok):
        if ok:
            self.result = 2 if self.state['pinned'] else 3
            self.pointer=(236.,316.)
            self.flash()
        else:
            self.result = 4
        self.message = 1.0 if ok else 1.7

    def advance(self, dt):
        dt = clamp(dt,0.,.12)
        held = self.held[0] if self.held else None
        dragging = held=='tabs' and self.dragging
        goal = self.tab_drag if dragging else self.state['style']
        self.tab.step(goal,DRAG if dragging else SLIDE,dt)
        self.lens.step(float(held=='tabs' or abs(goal-self.tab.x)>.06),PRESS,dt)
        self.slide.step(float(held=='slider'),PRESS,dt)
        self.value.step(self.state['refraction']/150.,(30.,1.),dt)
        # RangeSlider converts from fractions/second to the 32-unit rail.
        speed = self.value.v*TRACK/(8./32.)
        stretch = clamp(speed*3e-5*3.,-.04,.04)
        self.stretch += (stretch-self.stretch)*min(1.,dt*18.)
        if abs(self.stretch)<1e-6 and not speed:
            self.stretch=0.
        merged = held=='pin' or self.result in (2,3)
        self.drop.step(0. if merged else 1.,(13.,.7) if merged else (5.,.72),dt)
        self.closing = clamp(self.closing+(12. if merged else -12.)*dt,0.,1.)
        hovering = float(self.hover is not None and self.hover==self.button)
        self.xgrow.step(hovering,(17.,.42),dt)
        self.ygrow.step(hovering,(12.,.34),dt)
        self.press.step(float(held is not None),PRESS,dt)
        self.shine.step(float(held is not None),RISE if held else FADE,dt)
        lit = self.glow_hold>0. or (held is not None and held not in ('card','slider','tabs'))
        self.glow_hold = max(0.,self.glow_hold-dt)
        speed = (60. if self.button=='pin' else 24.) if lit else 5.5
        self.glow.step(self.level if lit else 0.,(speed,1.),dt)
        self.spread.step(float(lit or self.glow.x>.004),(5.,1.),dt)
        if self.message>0.:
            self.message -= dt
            if self.message<=0.:
                if self.result in (2,3):
                    return 'close'
                self.result = 0

    def vectors(self, pinned, dimension, world):
        if pinned:
            tune = [float(self.state['style']),0.,self.state['refraction']/150.,0.]
            code,action,touch = -1.,[0.]*3,[0.,0.,0.,1.]
        else:
            tune = [self.tab.x,self.lens.x,self.value.x,self.slide.x]
            # 3 + 8 + 8 + 5 bits in one exact float. Negative denotes HUD.
            code = float(IDS[self.button] + 8*int(255.*clamp(self.shine.x,0.,1.)+.5)
                         +2048*int(255.*clamp(self.spread.x,0.,1.)+.5)
                         +524288*int(31.*self.closing+.5))
            # The thumb stretches instead of taking a button's hover grow.
            width = self.stretch/.08 if self.button=='slider' else self.xgrow.x
            action = [width,self.ygrow.x,self.press.x]
            touch = [self.pointer[0],self.pointer[1],self.glow.x if self.glow.x>.004 else 0.,self.drop.x]
        status = self.result or int(self.state['pinned'])
        selected = 0 if pinned else IDS[self.hover]
        word = (1000*min(3,max(0,dimension))+500*int(self.state['coords'])
                +50*status+10*self.state['corner']+selected)
        # Keep tab and slider movement, separation, time and coordinates at full precision.
        packed = [pair(1024.+action[0]*2048.,1024.+action[1]*2048.),
                  pair(1024.+action[2]*2048.,touch[2]*1024.),
                  pair((touch[0]+32.)*8.,(touch[1]+32.)*8.),touch[3]]
        return tune,packed,list(world),code,float((word+1)*(-1 if pinned else 1))
