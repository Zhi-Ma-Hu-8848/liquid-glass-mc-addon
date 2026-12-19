# -*- coding: utf-8 -*-
from __future__ import division

import mod.client.extraClientApi as api
from liquidglass.model import BOUNDS, hit
from liquidglass.catalog import at
from liquidglass.studio import at as studio_rect, board, ZOOM


class Surface(api.GetScreenNodeCls()):
    def __init__(self,namespace,name,params):
        super(Surface,self).__init__(namespace,name,params)
        self.owner = api.GetSystem('liquidglass','client')
        self.ready = False
        self.rect = None

    def element(self,name):
        return self.GetBaseUIControl('/root/'+name)

    def begin(self):
        self.root = self.GetBaseUIControl('/root')
        self.ready = True

    def bind(self,name):
        button=self.element(name).asButton()
        button.AddTouchEventParams({'isSwallow':True})
        return button

    def place(self,control,bounds,resize_children=False):
        x,y,s = self.rect
        a,b,w,h = bounds
        control.SetSize((w*s,h*s),resize_children)
        control.SetPosition((x+a*s,y+b*s))


class Hud(Surface):
    def Create(self):
        self.begin()
        self.SetIsHud(1)
        self.entry = self.bind('entry')
        self.watch = self.bind('watch')
        self.entry.SetButtonTouchUpCallback(self.open)
        self.watch.SetButtonTouchUpCallback(self.open)
        self.state = None
        self.display(True,False)

    def display(self,visible,pinned):
        if self.state != (visible,pinned):
            self.state=visible,pinned
            self.entry.SetVisible(visible and not pinned)
            self.watch.SetVisible(visible and pinned)
            self.rect=None

    def open(self,args):
        self.owner.request_open()

    def arrange(self,rect):
        if rect!=self.rect:
            self.rect=rect
            self.place(self.watch,BOUNDS['card'])

    def Destroy(self):
        self.ready=False
        if self.owner.hud is self:
            self.owner.hud=None


class Panel(Surface):
    def Create(self):
        self.begin()
        self.owner.hide_native()
        self.controls={}
        self.mouse=None
        self.touch_pos=None
        self.failure=False
        for name in BOUNDS:
            button=self.bind(name)
            self.controls[name]=button
            button.SetButtonTouchDownCallback(lambda a,k=name:self.pointer(k,'down',a))
            button.SetButtonTouchMoveCallback(lambda a,k=name:self.pointer(k,'move',a))
            button.SetButtonTouchUpCallback(lambda a,k=name:self.pointer(k,'up',a))
            button.SetButtonTouchCancelCallback(lambda a,k=name:self.pointer(k,'cancel',a))
            button.SetButtonScreenExitCallback(lambda a,k=name:self.pointer(k,'cancel',a))
        self.canvas=self.bind('gallery_input')
        self.canvas.SetButtonTouchDownCallback(lambda a:self.pointer(None,'down',a))
        self.canvas.SetButtonTouchMoveCallback(lambda a:self.pointer(None,'move',a))
        self.canvas.SetButtonTouchUpCallback(lambda a:self.pointer(None,'up',a))
        self.canvas.SetButtonTouchCancelCallback(lambda a:self.pointer(None,'cancel',a))
        self.canvas.SetButtonScreenExitCallback(lambda a:self.pointer(None,'cancel',a))
        self.fields=dict((n,self.element(n).asTextEditBox()) for n in ('input','search'))
        self.caption=self.element('custom').asLabel()
        self.specimen=self.element('specimen').asTextEditBox()
        self.sample=self.element('sample').asLabel()
        self.change()

    def change(self):
        gallery=self.owner.in_gallery or self.owner.in_studio
        self.rect=None
        self.sync=-1
        self.fields_visible=()
        self.mouse=self.touch_pos=None
        for value in self.controls.values():
            value.SetVisible(not gallery)
        self.canvas.SetVisible(gallery)
        self.caption.SetVisible(False)
        self.specimen.SetVisible(False)
        self.sample.SetVisible(False)
        for field in self.fields.values():
            field.SetVisible(False)
        size=self.root.GetSize()
        if min(size)>1:
            if self.owner.in_studio:
                self.arrange(studio_rect(*size))
            else:
                self.arrange(at(*size) if gallery else self.owner.model.position(size[0],size[1],False))

    def native_fields(self):
        g=self.owner.gallery
        view=(g.page==1 and g.popup in (None,'results'),g.page==1 and not g.popup,
              g.title if g.page==3 and g.turn<0. else u'',self.rect,bool(g.query),bool(g.label))
        if view!=self.fields_visible:
            self.fields_visible=view
            for i,name in enumerate(('search','input')):
                control=self.fields[name]
                control.SetVisible(view[i])
                if view[i]:
                    # Keep icon and padding clickable. The native clipper stops before the clear droplet.
                    scale=self.rect[2]
                    width=(370.,310.)[i]-(48. if view[i+4] else 0.)
                    self.place(control,(0.,(136.,256.)[i],width,44.),True)
                    content=self.element(name+'/centering_panel')
                    content.SetSize(((width-57.)*scale,36.*scale),True)
                    content.SetPosition((49.*scale,4.*scale))
                    label=self.element(name+'/centering_panel/clipper_panel/display_text')
                    if label:
                        label.asLabel().SetTextFontSize(max(.55,self.rect[2]*2.12))
            self.caption.SetVisible(bool(view[2]))
            if view[2]:
                self.place(self.caption,(631.,99.,242.,23.))
                self.caption.SetText(view[2].encode('utf8'))
                self.caption.SetTextFontSize(max(.55,self.rect[2]*2.12))
        if self.sync!=g.sync:
            self.sync=g.sync
            for name,value in [('search',g.query),('input',g.label)]:
                self.fields[name].SetEditText(value.encode('utf8'))

    def specimen_field(self):
        v=self.owner.studio
        field=v.field()
        sample=v.board_name if v.page==16 and v.board_name!=u'Spring launch' and v.open.x<.04 else u''
        view=(field,sample,self.rect,v.page)
        if self.fields_visible!=view:
            self.fields_visible=view
            self.specimen.SetVisible(field is not None)
            self.sample.SetVisible(bool(sample))
            scale=self.rect[2]*ZOOM
            if field:
                x,y,w,h=field
                a,b=board(x-w*.5,y-h*.5)
                self.place(self.specimen,(a,b,w*ZOOM,h*ZOOM),True)
                content=self.element('specimen/centering_panel')
                content.SetSize((w*scale,h*scale),True)
                content.SetPosition((0.,0.))
                label=self.element('specimen/centering_panel/clipper_panel/display_text')
                if label:
                    label.asLabel().SetTextFontSize(max(.48,scale*1.29))
            if sample:
                self.place(self.sample,(316.,333.5,238.,21.))
                self.sample.SetText(sample.encode('utf8'))
                self.sample.SetTextFontSize(max(.48,scale*1.28))
        if self.sync!=v.sync:
            self.sync=v.sync
            self.specimen.SetEditText(v.text.encode('utf8'))

    def read_fields(self):
        if self.owner.in_studio:
            v=self.owner.studio
            if self.sync==v.sync and self.fields_visible and self.fields_visible[0] and v.field():
                text=self.specimen.GetEditText()
                if text is not None:
                    v.set_text(text)
            return
        g=self.owner.gallery
        if g.page!=1 or self.sync!=g.sync or not self.fields_visible:
            return
        for i,name in enumerate(('search','input')):
            if self.fields_visible[i]:
                text=self.fields[name].GetEditText()
                if text is not None:
                    g.set_text(name,text)

    def error(self):
        if self.failure:
            return
        self.failure=True
        self.canvas.SetVisible(False)
        for field in self.fields.values():
            field.SetVisible(False)
        self.caption.SetVisible(False)
        self.specimen.SetVisible(False)
        self.sample.SetVisible(False)
        self.element('error').SetVisible(True)
        for button in self.controls.values():
            button.SetVisible(False)

    def arrange(self,rect):
        if self.owner.in_studio:
            self.rect=rect
            self.specimen_field()
            return
        if self.owner.in_gallery:
            self.rect=rect
            self.native_fields()
            return
        if self.rect==rect:
            return
        self.rect=rect
        for name,button in self.controls.items():
            self.place(button,BOUNDS[name])

    def local(self,pos):
        model=self.owner.model
        x,y,s = model.xy if model.held and not (self.owner.in_gallery or self.owner.in_studio) else self.rect
        root=self.root.GetGlobalPosition()
        return ((pos[0]-root[0]-x)/s,(pos[1]-root[1]-y)/s)

    def pointer(self,name,phase,args):
        if not self.ready or not self.rect or self.failure:
            return
        model=self.owner.model
        touch=args.get('TouchId',0)
        if (self.owner.in_gallery or self.owner.in_studio)!=(name is None):
            return
        if name and phase!='down' and model.held!=(name,touch):
            return
        x,y=args.get('TouchPosX'),args.get('TouchPosY')
        if x is None or y is None or (x==0 and y==0):
            pos=self.mouse or self.touch_pos
        else:
            pos=x,y
        if not pos:
            control=self.controls[name] if name else self.canvas
            origin=control.GetGlobalPosition()
            size=control.GetSize()
            pos=origin[0]+size[0]*.5,origin[1]+size[1]*.5
        self.touch_pos=pos
        p=self.local(pos)
        size=self.root.GetSize()
        if self.owner.in_gallery or self.owner.in_studio:
            gallery=self.owner.studio if self.owner.in_studio else self.owner.gallery
            if phase=='down':
                self.read_fields()
                gallery.down(p,touch)
            elif phase=='move':
                gallery.move(p,touch)
            else:
                self.owner.gallery_action(gallery.release(p,touch,phase=='cancel'))
                if self.owner.motion is None:
                    gallery.focus(None)
            return
        if phase=='down':
            model.down(name,p,touch,size)
        elif phase=='move':
            model.move(p,touch,size)
        else:
            action=model.release(p,touch,size,phase=='cancel')
            if action in ('close','gallery'):
                self.owner.pending=action
            elif action=='pin':
                self.owner.toggle_pin()
            if self.owner.motion is None:
                model.focus(None)

    def poll(self,size):
        if (self.owner.in_gallery or self.owner.in_studio) and not self.failure:
            self.read_fields()
        if not self.rect or self.owner.motion is None or self.failure:
            return
        pos=self.owner.motion.GetMousePosition()
        if not pos:
            return
        if self.owner.in_gallery or self.owner.in_studio:
            g=self.owner.studio if self.owner.in_studio else self.owner.gallery
            point=self.local(pos)
            if g.held:
                if self.mouse and self.mouse!=pos:
                    g.move(point,g.held[1])
            else:
                g.focus(g.hit(point))
            self.mouse=pos
            return
        model=self.owner.model
        if model.held:
            if self.mouse and self.mouse!=pos:
                model.move(self.local(pos),model.held[1],size)
        else:
            model.focus(hit(self.local(pos)))
        self.mouse=pos

    def Destroy(self):
        self.ready=False
        self.owner.dismissed(self)
