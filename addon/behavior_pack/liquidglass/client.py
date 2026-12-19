# -*- coding: utf-8 -*-
"""NetEase client system. No server commands or world changes are required."""
from __future__ import division
import math
import time
import traceback

import mod.client.extraClientApi as api
from liquidglass.model import GlassModel
from liquidglass.gallery import Gallery
from liquidglass.catalog import at
from liquidglass.studio import Studio, EFFECTS, at as studio_rect

SETTING = 'liquidglass_world_clock_v1'
PANEL = 'lg_panel'
LABELS = 'lg_lettering'
STYLE_KEY = 'liquidglass_gallery_style_v1'
SHOW = ('lg_gallery','lg_caption','lg_overlay')


class Pipeline(object):
    def __init__(self, post):
        self.post = post
        self.owned = []
        self.last_size = None
        self.sent = {}
        self.fault = None

    def close(self):
        for name in self.owned[::-1]:
            try:
                if self.post.SetEnableByName(name,False) is not False:
                    self.owned.remove(name)
            except Exception:
                traceback.print_exc()
        self.sent.clear()
        self.last_size = None

    def draw(self, size, frame, vectors):
        tune,action,world,control,options=vectors
        return self.send(size,(PANEL,LABELS),
                         {PANEL:dict(frame=frame+[control],tune=tune,action=action),
                          LABELS:dict(frame=frame+[options],tune=tune,world=world)})

    def send(self,size,order,params):
        if self.fault:
            return False
        try:
            if self.last_size != (size,order):
                self.close()
                if self.owned:
                    raise RuntimeError('Cannot detach glass passes')
                for name in order:
                    self.owned.append(name)
                    if self.post.SetEnableByName(name,True) is False:
                        raise RuntimeError('Cannot activate '+name)
                for src in range(5):
                    if self.post.PostPassResultToOtherPass(order[0],src,order[0],6,3+src) is False:
                        raise RuntimeError('Missing glass mip %s'%src)
                self.last_size = size,order
            for effect in order:
                for name,value in params[effect].items():
                    if self.sent.get((effect,name)) != value:
                        if self.post.SetParameter(effect,name,value) is False:
                            raise RuntimeError('Unbound parameter '+effect+'/'+name)
                        self.sent[effect,name] = list(value)
            return True
        except Exception as error:
            self.fault = str(error)
            traceback.print_exc()
            self.close()
            return False


class GlassClient(api.GetClientSystemCls()):
    def __init__(self, namespace, system_name):
        super(GlassClient,self).__init__(namespace,system_name)
        self.ui_ready = self.loaded = self.destroying = False
        self.panel = self.hud = self.motion = None
        self.pending = None
        self.was_hidden = None
        self.keys=set()
        self.in_gallery=False
        self.in_studio=False
        self.studio=Studio()
        self.gallery=Gallery()
        self.model = GlassModel()
        self.world = (0.,0.,0.,.5)
        self.dimension = 0
        self.last = time.time()
        self.sample_at = 0.
        self.problem = None
        self.factory = api.GetEngineCompFactory()
        level = api.GetLevelId()
        self.game = self.factory.CreateGame(level)
        self.view = self.factory.CreatePlayerView(level)
        self.config = self.factory.CreateConfigClient(level)
        self.pipeline = Pipeline(self.factory.CreatePostProcess(level))
        self.events = [('UiInitFinished',self.init_ui), ('OnLocalPlayerStopLoading',self.init_player),
                       ('OnKeyPressInGame',self.key), ('MouseWheelClientEvent',self.wheel),
                       ('GameRenderTickEvent',self.tick)]
        for event,handler in self.events:
            self.ListenForEvent(api.GetEngineNamespace(),api.GetEngineSystemName(),event,self,handler)

    def init_ui(self,args=None):
        if self.ui_ready:
            return
        api.RegisterUI('liquidglass','hud','liquidglass.screen.Hud','liquidglass.hud')
        api.RegisterUI('liquidglass','panel','liquidglass.screen.Panel','liquidglass.panel')
        self.ui_ready = True
        self.prepare()

    def init_player(self,args=None):
        player = api.GetLocalPlayerId()
        self.position = self.factory.CreatePos(player)
        self.query = self.factory.CreateQueryVariable(player)
        if api.GetPlatform()==0:
            self.motion = self.factory.CreateActorMotion(player)
        if not self.loaded:
            try:
                self.model = GlassModel(self.config.GetConfigData(SETTING,False))
                self.gallery=Gallery(self.config.GetConfigData(STYLE_KEY,False))
            except Exception as error:
                print('[LiquidGlass] preferences unavailable: '+str(error))
        self.loaded = True
        self.prepare()

    def prepare(self):
        if self.loaded and self.ui_ready and self.hud is None:
            self.hud = api.CreateUI('liquidglass','hud',{'isHud':1})

    def store(self):
        if not self.model.dirty:
            return True
        try:
            saved = bool(self.config.SetConfigData(SETTING,dict(self.model.state),False))
        except Exception:
            traceback.print_exc()
            saved = False
        if saved:
            self.model.dirty = False
        return saved

    def toggle_pin(self):
        model = self.model
        old = model.state['pinned']
        model.set_option('pinned',not old)
        saved = self.store()
        if not saved:
            model.set_option('pinned',old)
        model.feedback(saved)

    def gallery_action(self,action):
        if action=='save':
            try:
                ok=bool(self.config.SetConfigData(STYLE_KEY,dict(self.gallery.state),False))
            except Exception:
                traceback.print_exc()
                ok=False
            self.gallery.feedback(ok)
        elif action:
            self.pending=action

    def wheel(self,args):
        if self.panel and (self.in_gallery or self.in_studio) and self.panel.ready and api.GetTopScreen() is self.panel:
            if self.panel.mouse and self.panel.rect:
                view=self.studio if self.in_studio else self.gallery
                view.wheel(self.panel.local(self.panel.mouse),-1 if args.get('direction') else 1)

    def key(self,args):
        code=str(args.get('key'))
        down=str(args.get('isDown')) in ('1','True')
        if code not in ('27','71','75','76','13','37','38','39','40','49','50','51','52','53'):
            return
        if not down:
            self.keys.discard(code)
            return
        if code in self.keys:
            return
        self.keys.add(code)
        here=self.panel is not None and api.GetTopScreen() is self.panel
        targets={'71':'clock','75':'studio','76':'gallery'}
        if here and self.in_studio:
            view=self.studio
            if code=='27':
                self.pending=view.back()
                return
            if code not in targets:
                p=self.panel.local(self.panel.mouse) if self.panel.ready and self.panel.mouse else (420.,344.)
                self.pending=view.navigate(int(code),p)
                return
            if view.edit or view.popup:
                return
        if here and self.in_gallery:
            if code=='27':
                self.pending=self.gallery.back()
                return
            if code=='13':
                self.gallery.enter()
                return
            if code not in targets:
                p=self.panel.local(self.panel.mouse) if self.panel.ready and self.panel.mouse else self.gallery.pointer
                self.gallery.navigate(int(code),p)
                return
            if self.gallery.edit or self.gallery.popup:
                return
        if here and code=='27':
            self.pending='close'
        elif code in targets:
            target=targets[code]
            if here:
                current='studio' if self.in_studio else ('gallery' if self.in_gallery else 'clock')
                self.pending='close' if target==current else target
            elif args.get('screenName') in ('hud_screen','hud.hud_screen','',None):
                self.request_open(target)

    def request_open(self,target='clock'):
        if not self.destroying and self.loaded and self.ui_ready and self.panel is None:
            self.pending=target

    def show(self,target):
        if not self.hud or self.destroying:
            return
        self.problem=None
        self.pipeline.fault=None
        self.in_gallery=target=='gallery'
        self.in_studio=target=='studio'
        self.studio=Studio()
        fresh=GlassModel(self.model.state)
        fresh.dirty=self.model.dirty
        self.model=fresh
        self.gallery.cancel()
        if self.panel is None:
            self.panel=api.PushScreen('liquidglass','panel')
        elif self.panel.ready:
            self.panel.change()

    def hide_native(self):
        if self.was_hidden is None:
            self.was_hidden = self.view.GetToggleOption('HIDE_HUD') == 1
            if not self.was_hidden:
                api.HideHudGUI(True)

    def restore_native(self):
        if self.was_hidden is False:
            api.HideHudGUI(False)
        self.was_hidden = None

    def dismissed(self, screen):
        if self.panel is not screen:
            return
        self.store()
        self.gallery.cancel()
        self.panel = None
        self.in_gallery=self.in_studio=False
        self.studio=Studio()
        self.pending = None
        self.restore_native()
        if not self.model.state['pinned']:
            self.pipeline.close()

    def poll_world(self, now):
        if now < self.sample_at and self.sample_at-now<1.:
            return
        self.sample_at = now+.08
        pos = self.position.GetFootPos()
        day = self.query.GetMolangValue('query.time_of_day')
        if pos and day is not None:
            self.world = tuple(float(math.floor(v)) for v in pos)+(float(day)%1.,)

    def tick(self,args=None):
        if not self.loaded or not self.ui_ready or self.destroying or self.hud is None:
            return
        now = time.time()
        dt = now-self.last
        self.last = now
        try:
            action,self.pending = self.pending,None
            if action in ('clock','gallery','studio'):
                self.show(action)
            elif action=='close' and self.panel is not None and api.GetTopScreen() is self.panel:
                api.PopScreen()
                return
            if self.problem:
                return
            self.render(now,dt)
        except Exception:
            self.problem = traceback.format_exc()
            print('[LiquidGlass] '+self.problem)
            self.pipeline.close()
            if self.panel and self.panel.ready:
                self.panel.error()

    def render(self,now,dt):
        panel = self.panel
        hud = self.hud
        if not hud.ready:
            return
        if panel:
            hud.display(False,False)
            if not panel.ready or api.GetTopScreen() is not panel:
                self.pipeline.close()
                return
            screen = panel
        else:
            visible = (api.GetTopUI() in (None,'','hud','hud_screen','hud.hud_screen')
                       and self.view.GetToggleOption('HIDE_HUD') != 1)
            pinned = self.model.state['pinned']
            hud.display(visible,visible and pinned and not self.pipeline.fault)
            if not visible or not pinned:
                if self.pipeline.owned:
                    self.pipeline.close()
                return
            screen = hud
        self.dimension = self.game.GetCurrentDimension()
        if self.dimension<0:
            self.pipeline.close()
            return
        size = tuple(screen.root.GetSize())
        viewport = self.game.GetScreenViewInfo()
        fb = self.game.GetScreenSize()
        if not viewport or not fb or min(size+tuple(fb))<=1:
            return
        gallery=panel and self.in_gallery
        studio=panel and self.in_studio
        if panel:
            panel.poll(size)
            if studio:
                self.studio.step(dt)
            elif gallery:
                self.gallery.step(dt,self.world[3])
            elif self.model.advance(dt)=='close':
                self.pending='close'
        if studio:
            rect=studio_rect(*size)
        else:
            self.poll_world(now)
            rect=at(*size) if gallery else self.model.position(size[0],size[1],panel is None)
        screen.arrange(rect)
        ratio=viewport[0]/float(size[0])
        origin=screen.root.GetGlobalPosition()
        frame=[(rect[0]+origin[0])*ratio,(rect[1]+origin[1])*ratio,rect[2]*ratio]
        identity=tuple(fb)+tuple(viewport)
        if studio:
            ok=self.pipeline.send(identity,EFFECTS,self.studio.vectors(frame))
        elif gallery:
            ok=self.pipeline.send(identity,SHOW,self.gallery.vectors(frame,self.dimension))
        else:
            values=self.model.vectors(panel is None,self.dimension,self.world)
            ok=self.pipeline.draw(identity,frame,values)
        if not ok and panel:
            panel.error()

    def Destroy(self):
        self.destroying = True
        self.store()
        self.pipeline.close()
        self.restore_native()
        if self.hud:
            self.hud.SetRemove()
            self.hud = None
        self.panel = None
        for event,handler in self.events:
            self.UnListenForEvent(api.GetEngineNamespace(),api.GetEngineSystemName(),event,self,handler)
