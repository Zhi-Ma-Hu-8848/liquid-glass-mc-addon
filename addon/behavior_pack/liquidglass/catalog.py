# -*- coding: utf-8 -*-
"""Coordinates shared by pointer hit testing, the shader headers and validation."""
from __future__ import division

# short title, component name, page, control to reveal, searchable synonyms
CATALOG = (
    (u'玻璃卡片','GlassCard',0,'card',u'世界时钟 实时 预览'),
    (u'流动徽标','GlassBadge',0,'badge',u'状态 标签'),
    (u'滑动确认','GlassSlideToConfirm',0,'hold',u'拖动 记录'),
    (u'普通按钮','GlassButton',0,'star',u'收藏 还原'),
    (u'按钮组','GlassButtonGroup',0,'group',u'工具栏 计数 加减'),
    (u'液滴按钮','GlassActionButton',0,'save',u'保存 操作'),
    (u'分段标签','GlassTabs',0,'style',u'透镜 切换 选项卡'),
    (u'范围滑杆','RangeSlider',0,'range',u'滑块 折射 进度条'),
    (u'开关','Switch',0,'live',u'实况 时间'),
    (u'复选框','Checkbox',0,'dial',u'勾选 多选 表盘'),
    (u'搜索框','GlassSearch',1,'search',u'查找 筛选'),
    (u'文本输入','GlassInput',1,'input',u'编辑框 校验 命名'),
    (u'选择器','GlassSelect',1,'select',u'选项 主题 颜色'),
    (u'日期滚轮','GlassDateReel',1,'reel',u'时间 年月日 选择器'),
    (u'下拉菜单','GlassDropdownMenu',2,'dropdown',u'操作'),
    (u'气泡弹层','GlassPopover',2,'popover',u'色板 配色'),
    (u'多级菜单','GlassMenu',2,'menu',u'子菜单 选项'),
    (u'对话框','GlassDialog',2,'dialog',u'弹窗 模态 重置'),
    (u'通知','GlassToaster',2,'toast',u'吐司 提示 消息'),
    (u'手风琴','GlassAccordion',2,'fold0',u'折叠 展开'),
    (u'轮播','GlassCarousel',3,'slides',u'幻灯片 景观'),
    (u'扫屏转场','sweepPage',3,'sweep',u'波浪 扫光 换色'),
    (u'滚动数字','GlassCounter',3,'number',u'计数器 翻动 数字')
)

# Logical top-left bounds. 48 high actions, 12 gaps and a 4-pixel lens gutter.
COMMON = [('nav',244,6,424,48),('clock',728,6,124,48),('exit',864,6,48,48),('studio',500,464,132,36)]
BASE = [
    ('badge',196,151,64,22),('card',0,134,280,168),('hold',0,374,280,48),
    ('star',316,134,160,48),('snap',488,134,48,48),('restore',548,134,48,48),
    ('minus',316,254,64,48),('plus',472,254,64,48),('zero',536,254,60,48),
    ('group',316,254,280,48),('save',316,374,280,48),
    ('style',632,134,280,48),('range',632,254,280,48),
    ('live',632,374,129,48),('dial',786,374,126,48)]
FIELDS = [
    ('search',0,134,370,48),('input',0,254,310,48),('submit',322,254,48,48),
    ('select',0,374,370,48),('reel',436,134,476,215),
    ('now',436,374,122,48),('pick',570,374,342,48)]
MENUS = [
    ('dropdown',0,134,246,48),('popover',0,254,246,48),('menu',0,374,246,48),
    ('dialog',292,134,246,48),('toast',292,254,246,48),('kind',292,374,246,48)]
MOTION = [
    ('slides',0,134,532,208),('prev',0,374,48,48),('next',484,374,48,48),
    ('play',183,374,48,48),('dots',231,374,118,48),('number',592,126,320,77),
    ('less',592,211,64,48),('dec',656,211,64,48),('inc',720,211,64,48),
    ('more',784,211,64,48),('reset',848,211,64,48),('direction',592,313,320,48),
    ('sweep',592,377,320,48)]
PAGES = (BASE,FIELDS,MENUS,MOTION)
REELS = (497.,592.,670.,765.,850.)
# Popup surfaces are also used to anchor their open and close transitions.
POPS = [
    ('results',0,190,370,232),('palette',0,187,370,179),
    ('quick',0,190,246,140),('swatches',0,310,246,112),
    ('prefs',0,187,246,179),('submenu',254,226,220,140),
    ('modal',252,137,408,226)]
POPCODE = dict((r[0],i+1) for i,r in enumerate(POPS))
EXTRA = [
    ('searchclear',322,134,48,48),('inputclear',262,254,48,48),
    ('cancel',276,291,144,48),('confirm',432,291,204,48)]
ALL = (COMMON+BASE+FIELDS+MENUS+MOTION+POPS+EXTRA+
       [('fold%d'%i,584,134+66*i,328,52) for i in range(3)])
RECT = dict((r[0],r[1:]) for r in ALL)
ID = dict((r[0],i+1) for i,r in enumerate(ALL))
ID[None]=0

def contains(bounds,p):
    x,y,w,h=bounds
    return x<=p[0]<x+w and y<=p[1]<y+h

def center(name):
    x,y,w,h=RECT[name]
    return x+w*.5,y+h*.5

def at(width,height):
    s=min(width/1000.,height/562.)
    return (width-912.*s)*.5,(height-500.*s)*.5,s

def match(text):
    needle=u''.join(text.lower().split())
    ordered=[]
    for index,(label,name,page,button,keywords) in enumerate(CATALOG):
        value=label.lower()+u' '+name.lower()+u' '+keywords
        if needle in value:
            ordered.append((not (label.startswith(needle) or name.lower().startswith(needle)),index))
    return [i for priority,i in sorted(ordered)]

def hint(name):
    aliases={'minus':'group','plus':'group','zero':'group','snap':'star','restore':'star',
             'submit':'input','inputclear':'input','searchclear':'search','now':'reel','pick':'reel',
             'fold1':'fold0','fold2':'fold0','kind':'toast','direction':'sweep'}
    if name in ('prev','next','play','dots'):
        name='slides'
    if name in ('less','dec','inc','more','reset'):
        name='number'
    for i,row in enumerate(CATALOG):
        if row[3]==aliases.get(name,name):
            return i+1
    return 0
