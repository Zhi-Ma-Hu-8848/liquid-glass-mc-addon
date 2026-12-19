# -*- coding: utf-8 -*-
from mod.common.mod import Mod


@Mod.Binding(name='LiquidGlassUI', version='1.3.0')
class LiquidGlassUI(object):
    @Mod.InitClient()
    def start(self):
        import mod.client.extraClientApi as api
        api.RegisterSystem('liquidglass', 'client', 'liquidglass.client.GlassClient')
