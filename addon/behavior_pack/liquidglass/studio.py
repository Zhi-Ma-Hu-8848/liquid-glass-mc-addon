# -*- coding: utf-8 -*-
"""Single-component exhibition. No IO, Minecraft state or callbacks to real actions.

The board uses 840 x 750 design units. Inside the display, (0,0) is the centre
of a 504 x 262 viewport. Hit testing and rendering use the same conversion.
"""
from __future__ import division
import math
from liquidglass.model import Spring, clamp, pair, DRAG, PRESS, SLIDE, RISE, FADE
from liquidglass.gallery import text_value, unit
from liquidglass.studio_panels import MENU, HEIGHT, ROWS, SUB, Sheet, Folds, SearchPreview, ranked, menu_row, REMINDER_WIDTH
from liquidglass.studio_motion import AXES, DISTANCES, nearest, Drum, Counter, ListMotion, Notice, ease, spring_at

EFFECTS = ('lg_studio', 'lg_studio_ink', 'lg_studio_fx')
ZOOM = 5./3.
CENTER = (420., 344.)
HEADER = 56.
# Center sweep uses a .25 s gather and up to 3.93 s of particle flight.
WAVE_LEAD = .030
WAVE_DURATION = WAVE_LEAD+.25+3.93
# Order and labels follow the five groups of the reference catalogue.
ITEMS = (
    ('GlassButton', u'按钮', 'glass-button.tsx', u'按下时玻璃向外膨胀，边缘会把背后的网格轻轻弯折。', u'按住 Play，移动鼠标观察边缘'),
    ('GlassActionButton', u'动作按钮', 'glass-action-button.tsx', u'箭头像水滴一样融入按钮，文字随加载过程变化，完成时漾开一圈蓝色波纹。', u'点击蓝色按钮，点 Start over 重播'),
    ('GlassButtonGroup', u'按钮组', 'glass-button-group.tsx', u'相邻的动作共享一块玻璃底板，独立按钮在悬停时展开文字，旁边的按钮会跟着移动。', u'悬停在图标上，点省略号展开菜单'),
    ('GlassSlideToConfirm', u'滑动确认', 'glass-slide-to-confirm.tsx', u'玻璃滑块经过文字时会放大笔画，拖到轨道末端完成确认，中途松手会弹回起点。', u'按住黑色方块，向右拖到底'),
    ('sweepPage', u'扫光动效', 'glass-sweep.ts', u'一圈彩色波浪从按钮中心扩散，掠过的画面先收拢再展开。', u'点击 Pay now 预览扫光，点击下方文字重播'),
    ('Switch', u'开关', 'Switch.tsx', u'拨动时，白色旋钮鼓成一颗清透镜片，松开后带着弹性落在轨道的一端。', u'点击开关，或左右拖动旋钮'),
    ('Checkbox', u'复选框', 'Checkbox.tsx', u'方形和圆形的玻璃罩覆盖着勾选标记，按下时轮廓和标记一起变形。', u'分别点击两行，观察勾选动画'),
    ('RangeSlider', u'滑块', 'RangeSlider.tsx', u'拖动时，白色滑块会拉长成一枚透明胶囊，镜片下方的蓝色轨道随之弯曲。', u'点击轨道或按住滑块左右拖动'),
    ('GlassSelect', u'选择器', 'glass-select.tsx', u'选项列表从触发按钮中膨胀展开，选择后再收回同一块玻璃。', u'点开列表，选择任意可用选项'),
    ('GlassSearch', u'搜索框', 'glass-search.tsx', u'输入时玻璃面板向下展开，显示示例匹配项，点清除按钮可回到初始状态。', u'输入 Notes 试试，示例只在本页显示'),
    ('GlassInput', u'输入框', 'glass-input.tsx', u'磨砂玻璃输入框在聚焦时亮起边缘，内容不完整时会轻轻晃动并给出提示。', u'试填示例地址，点击 Subscribe 预览反馈'),
    ('GlassDateReel', u'日期滚轮', 'glass-date-reel.tsx', u'六列数字沿弧面滚动，离开中心时逐渐变小和淡出，松手后自动吸附到选中行。', u'上下拖动、滚动鼠标或点快捷时间'),
    ('GlassTabs', u'标签页', 'glass-tabs.tsx', u'选中项化作一枚放大镜，在标签之间滑动，距离读数也会随之滚动。', u'点选标签，或按住透镜左右滑动'),
    ('GlassMenu', u'菜单', 'glass-menu.tsx', u'圆形按钮自身展开为玻璃菜单，分组和子菜单从同一块玻璃延伸出来。', u'点省略号，再选择 Move to 展开子菜单'),
    ('GlassDropdownMenu', u'下拉菜单', 'glass-dropdown-menu.tsx', u'操作列表从胶囊下方展开，分隔线和红色文字将末项与常用操作区分开。', u'点击 Options，移入列表观察高亮'),
    ('GlassAccordion', u'折叠面板', 'glass-accordion.tsx', u'收起时是一条玻璃胶囊，展开后变成一张能容纳正文的磨砂卡片。', u'点加号展开，用上下箭头切换条目'),
    ('GlassDialog', u'对话框', 'glass-dialog.tsx', u'玻璃对话框轻轻放大，背后的内容渐暗，关闭时缩小淡出。', u'点开对话框，试试输入、取消和确认'),
    ('GlassPopover', u'气泡浮层', 'glass-popover.tsx', u'小型玻璃浮层从按钮位置展开，选中时间后收拢，按钮显示所选时间。', u'点击 Remind me，选择一个示例时间'),
    ('GlassToaster', u'轻提示', 'glass-toast.tsx', u'多条玻璃提示依次浮入并堆叠，短暂停留后自动消失，也可以手动收起。', u'连续点击 Notify，叠放多条提示'),
    ('GlassCard', u'卡片', 'glass-card.tsx', u'内容停在磨砂玻璃表面，边缘会折射从下方滑过的彩色胶囊。', u'观察两行色带从卡片下方交错滑过'),
    ('GlassBadge', u'徽章', 'glass-badge.tsx', u'小尺寸玻璃徽章浮在卡片边缘，文字连续流过橙色镜片，在两端逐渐弯折。', u'悬停在 New 上，加快文字流动'),
)
# Centre, width and first/last page (exclusive). 0 = browse all components.
FILTERS = ((36,72,0,21),(136,112,0,5),(256,112,5,12),(376,112,12,16),
           (496,112,16,19),(608,96,19,21))
LABELS = (u'全部',u'按钮与操作',u'选择与输入',u'导航与结构',u'浮层与反馈',u'内容展示')
SAMPLES = ('Calendar','Maps','Notes','Prayer times','Qibla','Quran',
           'Friday khutbah notes.md','Hajj checklist.pdf','Nawawi forty hadith.pdf',
           'Ramadan plan.md','Sirah reading list.md','Zakat sheet.xlsx',
           'Bilal ibn Rabah','Muadh ibn Jabal','Musab ibn Umayr','Umar ibn al-Khattab',
           'New note','Give sadaqah','Mute for prayer','Night mode')
# Target IDs are also decoded in lg_studio.h.
ROW, CHILD, NOTICE, FILTER = 14,20,23,26
PREV, NEXT, GALLERY, EXIT, OUT, CLEAR = 32,33,34,35,36,37
TAB_W = (43.8,53.3,56.9,46.8)
TAB_X = (-83.1,-31.5,26.7,81.5)


def at(width,height):
    s=min(width/1000.,height/(694.+HEADER))
    return (width-840.*s)*.5,(height-(694.-HEADER)*s)*.5,s


def board(x,y):
    return (CENTER[0]+x*ZOOM,CENTER[1]+y*ZOOM)


def local(p):
    return ((p[0]-CENTER[0])/ZOOM,(p[1]-CENTER[1])/ZOOM)


def inside(p,cx,cy,w,h):
    return abs(p[0]-cx)<=w*.5 and abs(p[1]-cy)<=h*.5


class Studio(object):
    def __init__(self):
        self.sync=0
        self.group=0
        self.show(0)

    def show(self,page):
        # Recreate the specimen on every page change. In particular, do not
        # retain anything typed into the three temporary demonstration fields.
        self.page=page
        self.sync+=1
        self.time=self.elapsed=self.effect=self.done=self.shake=self.phase=0.
        self.popup=self.child=self.edit=self.dragged=False
        self.held=None
        self.hover=self.active=self.cursor=0
        self.start=self.pointer=(0.,0.)
        self.grow,self.press,self.open,self.sub=Spring(),Spring(),Spring(),Spring()
        self.value={5:1.,6:1.,7:.4,12:1.}.get(page,0.)
        self.goal=self.value
        self.a,self.b=Spring(self.value),Spring()
        self.other=0.
        self.light,self.grow_y,self.content=Spring(),Spring(),Spring(1.)
        self.stretch=self.held_time=self.halo=0.
        self.flash,self.spread=Spring(),Spring()
        self.flash_hold=0.
        if page in (1,4):
            self.elapsed=8.
        self.trail=[]
        self.travel=False
        self.cap=[Spring(),Spring()]
        self.counter=Counter('40' if page==7 else DISTANCES[1])
        if page==12:
            self.a,self.b=Spring(TAB_X[1]),Spring(TAB_W[1])
        self.spawn=Spring(1.)
        self.apart=False
        self.tab_delay=0.
        self.collapse,self.morph,self.swell=Spring(),Spring(),Spring()
        self.dissolve,self.swap=Spring(),Spring()
        self.confirm_age=1.
        self.pop_x,self.pop_y=Spring(),Spring()
        self.arrived=self.confirmed=self.home=False
        self.rate=1.
        self.previous=1
        self.choice=-1
        self.text=u''
        self.board_name=u'Spring launch'
        self.result=0
        self.matches=list(range(len(SAMPLES)))
        self.first=0
        self.drum=Drum()
        self.sheet=Sheet()
        self.folds=Folds()
        self.search=SearchPreview()
        self.error_age=0.
        self.child_delay=0.
        self.child_dismissed=False
        self.pointing=False
        self.keyboard=False
        self.notices=[]
        self.expanded=False
        self.stack=ListMotion()
        self.last_notice=9.
        self.count=0

    def turn(self,delta):
        _,_,left,right=FILTERS[self.group]
        self.show(left+(self.page-left+delta)%(right-left))

    def clear(self):
        self.text=u''
        self.sync+=1
        self.first=0
        self.matches=list(range(len(SAMPLES)))
        self.result=0

    def set_text(self,text):
        value=text_value(text)
        if value==self.text:
            return
        self.text=value
        self.edit=True
        self.result=0
        self.shake=0.
        if self.page==9:
            q=value.lower().strip()
            self.search.reset()
            self.matches=ranked(SAMPLES,q)
            self.first=0
            self.popup=bool(q) or self.search.filter>=0
            self.cursor=ROW if self.popup else 0
            self.search.update(self,0.)

    def field(self):
        # Centre and size in specimen coordinates, excluding the icon and clear button.
        if self.page==9:
            return self.search.field()
        if self.page==10:
            return (-34.7+self.jitter(),0.,174.,31.)
        if self.page==16 and self.popup and self.open.x>.62:
            k=.92+.08*self.sheet.along.x
            return (0.,-.7*k,259.*k,30.*k)

    def jitter(self):
        if self.shake<=0.:
            return 0.
        step=clamp((.2-self.shake)/.04,0.,4.99999)
        i=int(step)
        path=(0.,-2.,2.,-2.,2.,0.)
        return .68*(path[i]+(path[i+1]-path[i])*ease(step-i,.42,0.,1.,1.))

    def submit(self):
        if self.page==10:
            # This only chooses the animation. The string is never sent or stored.
            self.result=1 if '@' in self.text[1:-1] else (2 if not self.text.strip() else 3)
            self.shake=.2 if self.result!=1 else 0.
            self.error_age=0.
            self.edit=False
        elif self.page==16:
            if self.text.strip():
                self.board_name=self.text.strip()[:18]
                self.popup=self.edit=False
                self.sync+=1
        elif self.page==9 and self.popup and self.matches:
            self.choose(self.cursor or ROW)

    def hit(self,p):
        if self.page!=16 or not self.popup:
            for i,(x,w,_,_) in enumerate(FILTERS):
                if inside(p,x,94-HEADER,w,35):
                    return FILTER+i
            if inside(p,-46,344,48,48):
                return PREV
            if inside(p,886,344,48,48):
                return NEXT
            if inside(p,727,31-HEADER,124,37):
                return GALLERY
            if inside(p,822,31-HEADER,38,38):
                return EXIT
        pos=local(p)
        x,y=pos
        n=self.page
        if n==9:
            if abs(x-self.pointer[0])+abs(y-self.pointer[1])>2.:
                self.pointing=True
            return self.search.target(x,y,self)
        if n==15:
            if self.popup or self.open.x>.54:
                for i,cy in enumerate((-19.,19.)):
                    if inside(pos,-172.5,cy,23.,23.):
                        return 6+i
                if inside(pos,172.5,-109.,23.,23.):
                    return 8
            for i in range(5):
                if inside(pos,*self.folds.bounds(i)):
                    return 1+i
            return OUT if self.popup else 0
        if self.popup:
            if abs(x-self.pointer[0])+abs(y-self.pointer[1])>2.:
                self.pointing=True
            if n==16:
                k=.92+.08*self.sheet.along.x
                if inside(pos,-73.5*k,51.*k,140.*k,33.*k):
                    return 2
                if inside(pos,73.5*k,51.*k,140.*k,33.*k):
                    return 3
                if inside(pos,0,-.7*k,286.*k,33.*k):
                    return 4
                return OUT if not inside(pos,0,0,305.*k,153.*k) else 0
            if n==8 and inside(pos,0,self.sheet.trigger_y(n,self.open.x),174.,33.):
                return OUT
            if self.child and n==13 and inside(pos,*SUB):
                return CHILD+int(clamp(math.floor((y-SUB[1]+40.5)/27.),0,2))
            mx,my,w,h,_=self.sheet.geometry(n,self.open.x,106.7+18.*self.a.x+23.*self.b.x,self.choice)
            if n==13 and self.child and inside(pos,63.,SUB[1],15.,42.):
                return ROW+3
            if inside(pos,mx,my,w,h):
                for i,dy in enumerate(ROWS[n]):
                    cy=my+dy*h/HEIGHT[n]
                    if inside(pos,mx,cy,w-8,(30 if n==17 else 27)*h/HEIGHT[n]):
                        if n==8 and i==3:
                            return 0
                        return ROW+i
                return 0
            return OUT
        if n==0:
            return 1 if inside(pos,0,0,94,47) else 0
        if n in (1,4):
            cy=-17 if n==1 else 0
            if inside(pos,0,cy,(104 if n==1 else 76) if self.result else (194 if n==1 else 113),39):
                return 1
            if (n==1 or self.result==2) and inside(pos,0,cy+(44 if n==1 else 40),103,24):
                return 2
        if n==2 and abs(y)<17:
            left=-125.-18.*self.a.x-23.*self.b.x
            for i,w in enumerate((27+36*self.a.x,72,68,27+46*self.b.x,35)):
                if left-2.5<=x<left+w+2.5:
                    return i+1
                left+=w+(0 if i==1 else 6)
        if n==3:
            if inside(pos,135,-41,219,73):
                return 1
            if not self.done and not self.arrived and inside(pos,62.5+146.*self.a.x,41,75,76):
                return 2
        if n==5 and inside(pos,0,0,152,34):
            return 1
        if n==6 and inside(pos,0,0,144,58):
            return 1 if y<0 else 2
        if n==7 and inside(pos,0,10,257,34):
            return 1
        if n==8 and inside(pos,0,10,174,35):
            return 1
        if n==10:
            if inside(pos,-43.5+self.jitter(),0,217,35):
                return 1
            if inside(pos,111.3,0,82,34):
                return 2
        if n==11:
            if inside(pos,0,-30,186,165):
                return 1
            for i,(cx,w) in enumerate(((-89,65),(-8,88),(82,81))):
                if inside(pos,cx,76,w,26):
                    return i+2
        if n==12 and inside(pos,0,50,220,42):
            if not self.held:
                self.pointer=pos
            return 1
        if n in (13,14,16,17,18):
            if n==16 and self.board_name!=u'Spring launch':
                return 1 if inside(pos,0,0,164,35) else 0
            if n==18:
                if self.expanded and self.stack.x>.4:
                    if inside(pos,176.,-105.,62.,22.):
                        return 42
                    if inside(pos,225.,-105.,22.,22.):
                        return 43
                for i,entry in enumerate(self.notices):
                    tx,ty,tw,th=entry.rect(self.stack.x)
                    if .275<=entry.age<5. and (inside(pos,tx,ty,tw,th) or inside(pos,tx-.5*tw+5.,ty-.5*th+3.,17.,17.)):
                        return NOTICE+i
            width=REMINDER_WIDTH[self.choice+1] if n==17 else {13:35,14:88,16:122,18:83}[n]
            if inside(pos,0,0,width,35):
                return 1
        if n==20 and (inside(pos,105,-51,54,25) or inside(pos,0,0,243,103)):
            return 1
        return 0

    def focus(self,name):
        name=name or 0
        if self.hover!=name and self.popup and self.pointing and ROW<=name<NOTICE:
            self.cursor=name
        self.hover=name
        if name!=ROW+3:
            self.child_dismissed=False
        if name and name!=self.active and not self.held:
            self.active=name
            self.grow,self.grow_y=Spring(),Spring()
            # Travel, release and afterglow can outlive a hover target.
            if self.page not in (5,7,12):
                self.press=Spring()

    def down(self,p,touch):
        if self.held:
            return
        name=self.hit(p)
        self.focus(name)
        self.held=name,touch
        self.start=self.pointer=local(p)
        self.held_time=0.
        self.trail=[(0.,self.start[0])]
        if name in (1,2,3,4,5):
            self.halo=.09
            self.flash_hold=.2
            self.spread=Spring()
        self.dragged=False
        self.initial=self.value
        if self.page==11 and name==1:
            self.drum.start(self.start[0])
        if self.page==7 and name==1:
            pc=clamp(self.press.x,0.,1.)
            hx=(66.+56.5*clamp(self.press.x,-.12,1.15))*.285
            inset=hx*(1.-.44*pc)
            centre=clamp(self.a.x*243.-22.*.285*pc,inset,243.-inset)-121.5
            self.grab=self.value
            if abs(self.start[0]-centre)>hx+8.*.285:
                self.grab=(self.start[0]+121.5)/243.
                self.range_value(self.grab)
        if self.page==12 and name==1:
            self.apart=not self.travel and nearest(self.start[0],TAB_X)!=int(self.value)

    def range_value(self,x):
        self.value=self.goal=math.floor(clamp(x,0.,1.)*100.+.5)/100.
        self.counter.change(str(int(round(self.goal*100.))),True)

    def speed(self):
        t,last=self.trail[0]
        span=self.held_time-t
        return (self.pointer[0]-last)/span if 0.<span<=.16 else 0.

    def move(self,p,touch):
        if not self.held or self.held[1]!=touch:
            return
        x,y=local(p)
        self.pointer=x,y
        dx,dy=x-self.start[0],y-self.start[1]
        self.dragged=self.dragged or (abs(dx)>=2.28 if self.page==5 else abs(dx)+abs(dy)>3.)
        if self.page in (3,5) and x!=self.trail[-1][1]:
            self.trail.append((self.held_time,x))
            while len(self.trail)>2 and self.held_time-self.trail[0][0]>.08:
                self.trail.pop(0)
        target=self.held[0]
        if self.page==3 and target==2:
            self.goal=clamp(dx/146.,0.,1.)
        if target!=1:
            return
        if self.page==5 and self.dragged:
            self.goal=clamp(self.initial+dx/(47.*28.*.76/60.),0.,1.)
        if self.page==7:
            self.range_value(self.grab+dx/243.)
        if self.page==11:
            self.drum.drag(dy)
        if self.page==12 and self.dragged:
            self.goal=float(nearest(x,TAB_X))

    def release(self,p,touch,cancel=False):
        if not self.held or self.held[1]!=touch:
            return
        target=self.held[0]
        if not cancel:
            self.move(p,touch)
        self.held=None
        n=self.page
        if n==11 and target==1:
            self.drum.release(local(p)[1],self.dragged,cancel)
            return
        if n==3 and target==2:
            commit=self.goal>=.9 or self.goal>=.5 and self.speed()>=.6*.68*1000.
            self.done=2.6 if not cancel and commit else 0.
            self.goal=float(bool(self.done))
            self.arrived=self.confirmed=self.home=False
            return
        if target==1 and n in (5,7,12):
            if n==12:
                self.apart=False
            if cancel or n==12 and abs(self.pointer[1]-50.)>58.:
                if n==7:
                    self.range_value(self.initial)
                else:
                    self.value=self.goal=self.initial
            elif n==5:
                velocity=self.speed()
                side=velocity>0 if abs(velocity)>=83.6 else self.goal>.5
                self.value=self.goal=float(side) if self.dragged else 1.-self.value
            elif n==12:
                self.select_tab(nearest(self.pointer[0],TAB_X))
            return
        if not cancel and target==self.hit(p):
            return self.choose(target)

    def select_tab(self,index):
        if self.value!=index:
            self.previous=int(self.value)
            self.counter.change(DISTANCES[index])
            self.tab_delay=0. if self.dragged else .027
            self.elapsed=0.
        self.value=self.goal=float(index)

    def choose(self,name):
        n=self.page
        if name==PREV or name==NEXT:
            self.turn(1 if name==NEXT else -1)
        elif name==EXIT:
            return 'close'
        elif name==GALLERY:
            return 'gallery'
        elif FILTER<=name<FILTER+len(FILTERS):
            self.group=name-FILTER
            self.show(FILTERS[self.group][2])
        elif name==OUT:
            self.popup=self.child=self.edit=False
            self.cursor=0
        elif n==9 and 38<=name<42:
            layer=name-38
            self.search.filter=layer if self.search.filter!=layer else -1
            self.search.reset()
            self.edit=True
            self.popup=bool(self.text.strip()) or self.search.filter>=0
            self.cursor=ROW if self.popup else 0
            self.first=0
            self.search.update(self,0.)
        elif name==CLEAR:
            self.search.filter=-1
            self.search.reset()
            self.clear()
            self.popup=False
            self.cursor=0
            self.edit=True
        elif ROW<=name<NOTICE:
            if n==13 and name==ROW+3:
                self.child=not self.child
                self.child_dismissed=not self.child
                self.child_delay=0.
                self.cursor=CHILD if self.child and self.keyboard else ROW+3
                return
            if n==9:
                i=name-ROW
                if not 0<=i<len(self.search.items):
                    return
                self.search.opened=self.search.items[i]
                self.clear()
                if self.search.filter>=0:
                    self.cursor=name
                    self.search.update(self,0.)
                    self.edit=True
                    return
            self.choice=name-ROW
            self.popup=self.child=self.edit=False
            self.cursor=0
        elif NOTICE<=name<FILTER:
            if name-NOTICE<len(self.notices):
                entry=self.notices[name-NOTICE]
                x,y,w,h=entry.rect(self.stack.x)
                px,py=self.pointer
                if px>x+w*.27 or (px<x-w*.4 and py<y-h*.16) or len(self.notices)==1:
                    entry.age=5.
                else:
                    self.expanded=not self.expanded
        elif n in (1,4):
            if name==1 and not self.result:
                self.result=1
                self.elapsed=0.
            elif name==2:
                self.result=0
                self.effect=self.elapsed=0.
        elif n==2 and name==5 or n in (8,13,14,17) and name==1:
            self.popup=True
            self.pointing=self.keyboard=False
            self.cursor=ROW+max(0,self.choice) if n in (8,17) else ROW
        elif n==6:
            if name==1:
                self.value=self.goal=1.-self.value
            elif name==2:
                self.other=1.-self.other
        elif n in (9,10):
            self.edit=name==1
            if n==9 and name==1:
                self.popup=bool(self.text.strip()) or self.search.filter>=0
                self.cursor=ROW if self.popup else 0
            elif n==10 and name==2:
                self.submit()
        elif n==11 and 2<=name<=4:
            self.drum.preset(name-2)
        elif n==15:
            if 1<=name<=5:
                self.popup=not (self.choice==name-1 and self.popup)
                self.choice=name-1
            elif name in (6,7):
                self.choice=int(clamp(self.choice+(-1 if name==6 else 1),0,4))
            elif name==8:
                self.popup=False
        elif n==16:
            if name==1:
                self.popup=True
                self.text=self.board_name
                self.sync+=1
            elif name==2:
                self.popup=self.edit=False
            elif name==4:
                self.edit=True
            elif name==3:
                self.submit()
        elif n==18 and name==1:
            self.last_notice=0.
            self.expanded=False
            self.notices.insert(0,Notice(self.count%4))
            self.count+=1
            self.notices=self.notices[:3]
        elif n==18 and name==43:
            for entry in self.notices:
                entry.age=max(5.,entry.age)
        elif n==18:
            self.expanded=False

    def key_choice(self,name):
        page,was=self.page,self.popup
        result=self.choose(name)
        if self.page==page and page in MENU and self.popup!=was:
            # Keys jump straight to the resting pose. Mouse and touch still
            # run the entire expansion, recoil and label animation.
            self.open,self.sub=Spring(float(self.popup)),Spring()
            self.sheet=Sheet()
            if self.popup:
                self.keyboard=True
                self.sheet.open_by_key(page)
        return result

    def back(self):
        if self.expanded:
            self.expanded=False
        elif self.child:
            self.child=False
            self.child_delay=0.
            self.child_dismissed=True
            self.cursor=ROW+3
        elif self.page==9 and self.popup:
            if self.text:
                self.clear()
                self.popup=self.search.filter>=0
                self.search.update(self,0.)
            else:
                self.search.filter=-1
                self.choose(OUT)
        elif self.popup or self.edit:
            self.key_choice(OUT)
        else:
            return 'close'

    def navigate(self,code,p):
        if self.held:
            return
        if code==13:
            if self.page in (9,10,16) and (self.popup or self.edit):
                self.submit()
            elif self.popup and self.cursor:
                self.key_choice(self.cursor)
            elif self.hover:
                return self.key_choice(self.hover)
            return
        delta=-1 if code in (37,38) else 1
        if self.popup:
            self.keyboard=True
            if self.page==15 and code in (38,40):
                self.choose(6 if delta<0 else 7)
            if self.page==13 and code==39 and self.cursor==ROW+3:
                self.choose(ROW+3)
            if self.child and code==37:
                self.back()
            if (self.page in MENU or self.page==9) and code in (38,40):
                base=CHILD if self.child else ROW
                n=3 if self.child or self.page in (8,9) else MENU[self.page][3]
                if self.page==9:
                    n=min(n,len(self.search.result))
                    if n<=0:
                        return
                    if self.cursor==ROW+n-1 and delta==1 and self.first+n<len(self.search.result):
                        self.first+=1
                        self.search.update(self,0.)
                        return
                    if self.cursor==ROW and delta==-1 and self.first:
                        self.first-=1
                        self.search.update(self,0.)
                        return
                self.cursor=base+(self.cursor-base+delta)%n
            return
        if self.edit:
            return
        if code in (37,39):
            self.turn(delta)
        if code in (38,40):
            self.wheel(p,delta)
        if 49<=code<=53:
            self.choose(FILTER+code-48)

    def wheel(self,p,delta):
        if self.held:
            return
        if self.popup:
            if self.page==9:
                self.first=int(clamp(self.first+delta,0,max(0,len(self.search.result)-3)))
                self.search.update(self,0.)
            else:
                self.navigate(38 if delta<0 else 40,p)
            return
        if self.page==11 and self.hit(p)==1:
            i=nearest(local(p)[0],AXES)
            self.drum.set(i,self.drum.value[i]+delta)
        elif self.page==7 and self.hit(p)==1:
            self.range_value(self.value-.05*delta)
        elif not self.edit:
            self.turn(delta)

    def slide(self,held,dt):
        if self.done and self.arrived:
            self.done=max(0.,self.done-dt)
        self.a.step(self.goal,DRAG if held else ((22.,.75) if self.home else SLIDE),dt)
        near=abs(self.a.x-self.goal)<66.*.06/146.
        self.press.step(float(held or not near),PRESS,dt)
        self.b.step(self.a.x,(17.,.8),dt)
        self.swell.step(float(held),(24.,.32),dt)
        if self.done and near:
            self.arrived=True
        self.collapse.step(float(bool(self.done) and self.arrived),(13.4,1.),dt)
        if self.arrived and not self.done and self.collapse.x<=.09:
            self.goal=0.
            self.home=True
            self.arrived=False
        success=self.collapse.x>.99 and bool(self.done)
        if success and not self.confirmed:
            self.pop_x.v+=29.
            self.pop_y.v+=18.7
            self.confirm_age=0.
        self.confirm_age=min(1.,self.confirm_age+dt)
        self.confirmed=success
        # Keep the success fill and check until the reopening track lets go.
        colour=success or (not self.done and self.dissolve.x>.5 and self.collapse.x>.75)
        self.dissolve.step(float(colour),(40.,1.),dt)
        self.swap.step(float(colour),(30.,1.),dt)
        self.morph.step(float(success),(20.,1.),dt)
        self.pop_x.step(0.,(17.,.42),dt)
        self.pop_y.step(0.,(12.,.34),dt)

    def tabs(self,held,dt):
        # A tap mounts the lens and the drums together at the next paint.
        if self.tab_delay>0. and not held:
            lag=min(dt,self.tab_delay)
            self.tab_delay-=lag
            dt-=lag
        self.counter.step(dt)
        dragging=held and self.dragged
        target=int(self.goal)
        point=clamp(self.pointer[0],TAB_X[0],TAB_X[-1])
        if held and self.apart and (dragging or self.held_time>=.1):
            self.apart=False
            target=nearest(point,TAB_X)
            self.goal=float(target)
            self.a,self.b=Spring(point),Spring(TAB_W[target])
            self.press,self.spawn=Spring(1.),Spring()
        x=point if dragging else TAB_X[target]
        motion=DRAG if dragging else SLIDE
        self.a.step(x,motion,dt)
        self.b.step(TAB_W[target],motion,dt)
        travelling=not dragging and abs(self.a.x-x)>.06*TAB_W[target]
        if self.travel and not travelling:
            self.halo=.06
        self.travel=travelling
        self.press.step(float(held and not self.apart or travelling),PRESS,dt)
        self.spawn.step(1.,PRESS,dt)

    def step(self,dt):
        dt=clamp(dt,0.,.1)
        self.time=(self.time+dt)%240.
        self.elapsed+=dt
        self.shake=max(0.,self.shake-dt)
        self.effect=max(0.,self.effect-dt)
        n=self.page
        down=self.held[0] if self.held else 0
        if self.held:
            self.held_time+=dt
        action=n in (1,4)
        pulse=action and self.result==2 and self.elapsed<1.14
        main=not action or (down==1 and not self.result)
        over=bool(self.hover) and self.hover==self.active
        hover=float(pulse or (over and (not action or self.hover==1 and not self.result)))
        self.grow.step(hover,(17.,.42),dt)
        self.grow_y.step(hover,(12.,.34),dt)
        self.content.step(1.08 if down else 1.+.04*hover,PRESS,dt)
        self.flash_hold=max(0.,self.flash_hold-dt)
        shining=self.flash_hold>0. or down and main
        self.flash.step(float(bool(shining)),(60. if shining else 5.5,1.),dt)
        self.spread.step(float(not shining),(5.,1.),dt)
        self.halo=max(0.,self.halo-dt)
        lit=bool(down) or self.halo>0.
        self.light.step(float(lit),RISE if lit else FADE,dt)
        if n not in (3,5,7,12):
            self.press.step(float(bool(down) and main or pulse),PRESS,dt)
        if n==13 and self.popup and self.hover==ROW+3 and not self.held and not self.child_dismissed:
            self.child_delay+=dt
            if self.child_delay>.12:
                self.child=True
        else:
            self.child_delay=0.
            if n==13 and self.popup and ROW<=self.hover<CHILD and self.hover!=ROW+3:
                self.child=False
        if n==9:
            self.search.update(self,dt)
        else:
            self.sheet.step(n,self.popup,self.open,dt)
        if n==13:
            self.sheet.submenu(self.child,self.sub,dt)
        if n in (1,4):
            if self.result==1 and self.elapsed>=(1.4 if n==1 else .6):
                self.result=2
                self.effect=WAVE_DURATION
                self.elapsed=0.
                self.flash_hold=.20
                self.spread=Spring()
            merged=self.result or down==1
            self.a.step(float(bool(merged)),(13.,.7) if merged else (5.,.72),dt)
        elif n==2:
            self.a.step(float(self.hover==1),(18.,.83),dt)
            self.b.step(float(self.hover==4),(18.,.83),dt)
        elif n==3:
            self.slide(down==2,dt)
        elif n==5:
            dragging=down==1 and self.dragged
            self.travel=not dragging and abs(self.a.x-self.goal)>.08
            self.a.step(self.goal,(40.,1.) if dragging else (15.,.7),dt)
            self.press.step(float(down==1 or self.travel),PRESS,dt)
        elif n==6:
            self.a.step(self.goal,(18.,1.),dt)
            self.b.step(self.other,(18.,1.),dt)
            for i,cap in enumerate(self.cap):
                cap.step(float(down==i+1 and self.hover==down),PRESS,dt)
        elif n==7:
            self.a.step(self.goal,(30.,1.),dt)
            strain=clamp(self.a.v*(243./.285)*.00009,-.04,.04)
            self.stretch+=(strain-self.stretch)*min(1.,dt*18.)
            self.press.step(float(down==1),PRESS,dt)
            self.counter.step(dt)
        elif n==12:
            self.tabs(down==1,dt)
        elif n==10 and self.result>=2:
            self.error_age+=dt
        elif n==11:
            self.drum.step(dt)
        elif n==15:
            self.folds.step(self.choice if self.popup else -1,dt)
        elif n==18:
            self.last_notice=min(9.,self.last_notice+dt)
            depth=0
            for i,entry in enumerate(self.notices):
                if entry.advance(dt,depth,self.expanded or self.hover==NOTICE+i,self.expanded):
                    depth+=1
            self.notices=[entry for entry in self.notices if entry.age<5.15]
            if len(self.notices)<2:
                self.expanded=False
            self.stack.step(float(self.expanded),dt)
        elif n==20:
            self.rate+=((3.5 if self.hover==1 else 1.)-self.rate)*min(1.,dt*1.6)
            self.phase=(self.phase+.4*self.rate*dt)%1.

    def vectors(self,frame):
        flags=int(self.popup)+2*int(self.child)+4*int(self.edit)+8*int(bool(self.text))
        key=self.page+32*(self.hover+64*(self.active+64*(self.group+8*flags)))
        px,py=self.pointer
        tune=[self.time,unit(self.grow.x,self.press.x),pair(2048.+px*6.,2048.+py*6.),unit(self.open.x,self.sub.x)]
        n=self.page
        data=[self.a.x,self.b.x,float(self.choice),float(self.cursor)]
        if n==0:
            data=[self.grow_y.x,self.content.x,self.light.x,self.flash.x]
            tune[3]=unit(self.spread.x,0.)
        elif n in (1,4):
            # Let the last frame of the outgoing label follow the moving
            # surface until the new label mounts. The sweep has its own clock.
            phase=self.result
            age=self.elapsed
            if phase:
                age-=.025
                if age<0.:
                    phase-=1
                    age=8.
            data=[self.a.x,float(phase),self.effect,min(8.,age)]
            tune[3]=unit(self.grow_y.x,self.flash.x)
        elif n==3:
            speed=clamp(abs(self.a.v)*146./(22.*66.),0.,1.)
            squash=clamp(-self.a.x*2.2,0.,.2)
            sx=(1.+.20*speed)*(1.-squash)*(1.+.12*self.pop_x.x)
            sy=(1.-.12*speed)*(1.+.5*squash)*(1.+.12*self.pop_y.x)
            data=[self.a.x,self.collapse.x,unit(self.morph.x,self.confirm_age),unit(sx,sy)]
            tune[2]=unit(self.dissolve.x,self.swap.x)
            tune[3]=unit(self.swell.x,speed)
        elif n==5:
            data[1]=self.light.x
        elif n==6:
            data[2:]=[p.x for p in self.cap]
        elif n==7:
            data[1:]=[self.light.x,self.stretch,self.value]
        elif n in (2,8,13,14,17):
            selected=self.keyboard or self.pointing or n in (8,17)
            data=self.sheet.data(n,self.open.x,self.a.x,self.b.x,self.choice,self.cursor if selected else 0,tune)
        elif n==9:
            data=self.search.data(self,tune)
        elif n==10:
            rise=spring_at(max(0.,self.error_age-.078),2.*math.pi/.24,.8)
            leave=ease((self.error_age-2.045)/.3,0.,0.,.58,1.)
            data=[self.jitter(),float(self.result),rise,leave]
            tune[3]=unit(self.flash.x,self.grow_y.x)
        elif n==11:
            data=self.drum.vectors()
            tune[3]=self.drum.label
        elif n==12:
            data=[self.a.x,self.b.x,self.spawn.x,self.value]
            tune[3]=unit(self.light.x,0.)
        elif n==15:
            data=self.folds.data(self.choice,tune,self.open.x)
        elif n==16:
            data[0]=int(self.board_name!=u'Spring launch')
            data[1]=.92+.08*self.sheet.along.x
            data[2]=self.sheet.quiet.x
        elif n==18:
            data=[entry.vector() for entry in self.notices]+[-1.]*(3-len(self.notices))+[self.last_notice]
            tune[2]=float(sum(int(round(entry.ink*255.))*256**i for i,entry in enumerate(self.notices)))
            tune[3]=unit(self.stack.x,self.flash.x)
        elif n==20:
            data[0]=self.phase
        params=dict(frame=frame+[float(key)],tune=tune,data=list(map(float,data)))
        output=dict((effect,params) for effect in EFFECTS)
        if n in (1,4):
            age=WAVE_DURATION-self.effect if self.result==2 else 0.
            since=age-WAVE_LEAD-.25
            front=ease(since/3.43,.22,1.,.36,1.)
            wave=tune[:]
            wave[2]=unit(ease((since+.35)/2.51,.42,0.,.58,1.),ease((since-.61)/3.,.42,0.,.58,1.))
            output['lg_studio_fx']=dict(frame=params['frame'],tune=wave,
                                        data=[max(0.,age-WAVE_LEAD),front,self.effect,float(self.result)])
        if n in (7,12):
            # The ink pass needs four separately animated number columns.
            # Other passes still receive the unrounded position and velocity.
            ink=tune[:]
            ink[2]=float(len(self.counter.cols)) if n==7 else pair(2048.+self.a.x*12.,self.b.x*32.)
            ink[3]=round(100.*self.value) if n==7 else float(self.value)+4.*round(256.*self.spawn.x)
            output['lg_studio_ink']=dict(frame=params['frame'],tune=ink,data=self.counter.vectors())
        return output

