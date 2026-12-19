// Label and icon ink is drawn after refraction. Transient sheets share the
// trigger's animated SDF, so the edges stay in register when the spring overshoots.
vec3 sGroupInk(vec3 c,vec2 q) {
    vec2 p=(q-sGroup(1.0).xy)/sSwell(1.0);
    float k=sat(SD.x);
    float a=sArrow(-(p+vec2(18.0*k,0.0))*1.36,.95);
    a+=sWord(p-vec2(7.0,0.0),S_BACK)*smoothstep(.52,1.0,k);
    c=mix(c,LG_WHITE,sat(a));
    p=(q-sGroup(2.0).xy)/sSwell(SI==3.0?3.0:2.0);
    float selected=SI==2.0?-34.0:35.0;
    float glow=(SI==2.0 || SI==3.0)?sat(SW*.17+SA*.35):0.0;
    c=mix(c,LG_WHITE,glow*sMask(sPill(p,vec4(selected,0.0,65.0,22.0))));
    c=mix(c,TYPE,sArchive(p+vec2(53.0,0.0))+sWord(p+vec2(24.5,0.0),S_ARCHIVE));
    c=mix(c,TYPE,sFlag(p-vec2(17.0,0.0))+sWord(p-vec2(43.2,0.0),S_REPORT));
    p=(q-sGroup(4.0).xy)/sSwell(4.0);
    k=sat(SD.y);
    c=mix(c,TYPE,sClock(p+vec2(22.0*k,0.0))+sWord(p-vec2(6.0,0.0),S_RINSE)*smoothstep(.52,1.0,k));
    return c;
}
// The label of a morphing trigger starts again when the sheet has
// actually settled. The icon leads the letters by up to 10 ms per glyph.
float sReturningWord(vec2 p,vec4 run,float count) {
    if(mod(SB,2.0)>.5) return SS*sWord(p,run);
    float column=floor(sat(3.0*p.x/run.z+.5)*count);
    float t=1.0-pow(1.0-sat((SS-.022-column*.01)/.4),1.62);
    return t*sBlurWord(p,run,(1.0-t)*6.8);
}
vec3 sTriggerInk(vec3 c,vec2 q) {
    vec2 p=(q-sTrigger().xy)/(1.0+.032*sHover(1.0)+.063*sDown(1.0));
    float a=0.0;
    bool morph=SP==14.0 || SP==17.0;
    if(morph && SS<=.0) return c;
    if(morph && mod(SB,2.0)>.5) p.y-=sExpansion().y;
    float iconIn=mod(SB,2.0)>.5?SS:smoothstep(.17,.38,SS);
    if(SP==2.0 || SP==13.0) a=sMore(p);
    else if(SP==8.0) {
        vec4 anchor=sTrigger();
        p=(q-anchor.xy)*vec2(174.0,32.6)/anchor.zw;
        a=sLeft(p-vec2(-74.0,0.0),stOption(sChoice()<0.0?4.0:sChoice()));
        a+=sChevron((p-vec2(70.0,0.0)).yx)*.66;
    } else if(SP==14.0) {
        a=sReturningWord(p+vec2(7.0,0.0),S_OPTIONS,7.0);
        a+=sChevron((p-vec2(22.0,0.0)).yx)*.66*iconIn;
    } else if(SP==16.0) {
        a=sRename(p+vec2(SD.x>.5?68.0:36.0,0.0));
        if(SD.x<.5) a+=sWord(p-vec2(9.0,0.0),S_LAUNCH);
    } else if(SP==17.0) {
        vec4 run=sChoice()<0.0?S_REMIND:stTimes(sChoice());
        a=iconIn*sAlarmIcon((p+vec2(.5*SD.x-19.7,0.0))*1.09);
        float count=sChoice()<0.0?9.0:(sChoice()==0.0?10.0:(sChoice()==1.0?12.0:16.0));
        a+=sReturningWord((p-vec2(8.4,0.0))*(sChoice()<0.0?.955:1.023),run,count);
    } else if(SP==18.0) {
        a=sBell(p+vec2(18.0,0.0));
        a+=sWord(p-vec2(8.5,0.0),S_NOTIFY);
    }
    float fade=SP==8.0 || SP==18.0?1.0:1.0-smoothstep(.01,.12,SO);
    if((SP==2.0 || SP==13.0) && mod(SB,2.0)<.5) fade=1.0-smoothstep(.0,.027,SO);
    if(morph) fade=1.0;
    return mix(c,TYPE,sat(a)*fade);
}
vec3 sFoldInk(vec3 c,vec2 q) {
    for(int i=0;i<5;i++) {
        float index=float(i),phase=sFoldAlpha(index);
        vec4 b=sFold(index);
        vec2 p=q-b.xy+vec2(.5*b.z,0.0);
        if(abs(p.y)>b.w*.5 || p.x<.0 || p.x>b.z) continue;
        float mask=sMask(sDist(q,b,19.0)+.48);
        if(phase<.0) {
            vec2 title=p/(.90-.10*phase);
            float ink=sCrossRing(title-vec2(18.0,0.0))+sLeft(title-vec2(34.5,0.0),stFold(index));
            c=mix(c,TYPE,sat(ink)*(-phase)*mask);
        } else if(phase>.0) {
            vec2 textAt=p-vec2(18.8,.5*(sFoldHeight(index)-b.w)+10.9*(1.0-phase));
            float offset=i==0?16.1:8.0;
            float letters=sLeft(textAt+vec2(.0,offset),stLine1(index));
            letters+=sLeft(textAt+vec2(.0,offset-16.1),stLine2(index));
            letters+=sLeft(textAt+vec2(.0,offset-32.2),stLine3(index));
            c=mix(c,TYPE,phase*sat(letters)*mask);
        }
        break;
    }
    if(SO>.02) {
        for(int i=0;i<3;i++) {
            vec2 p=(q-sFoldKey(float(i)).xy)/max(SO,.1);
            float selection=mod(SD.w,8.0)-1.0;
            float enabled=(i==0 && selection==0.0) || (i==1 && selection==4.0)?.4:1.0;
            float icon=i==2?sClose(p):sChevron(p.yx*(i==0?-.87:.87));
            c=mix(c,TYPE,icon*sat(SO)*enabled);
        }
    }
    return c;
}
vec3 sModal(vec3 c,vec2 q) {
    float t=sat(SO);
    // The optically rendered pane is already blended against the dimmed
    // backdrop. Keep its controls in the same opacity group during the fade.
    vec3 behind=CANVAS*(1.0-.30*sat(SD.z))*(1.0-.16*t);
    vec3 lift=(1.0-t)*(vec3(.963)-behind);
    vec2 p=q/max(.9,SD.y);
    c=mix(c,TYPE-lift,t*sLeft((p-vec2(-137.5,-52.0))*1.35,S_RENAME));
    c=mix(c,GREY-lift,t*sLeft((p-vec2(-137.5,-34.0))*1.10,S_MESSAGE));
    float d=sPill(p,vec4(0.0,-.7,285.8,32.6));
    c=mix(c,vec3(.885)-lift,t*.81*sMask(d));
    if(SEDIT) c=mix(c,BLUE,t*.57*sStroke(d,.72));
    bool cancel=p.x<0.0;
    vec2 z=p-vec2(cancel?-73.5:73.5,51.0);
    float k=sHover(cancel?2.0:3.0);
    float mask=sMask(lgBox(z,vec2(70.0,16.3)+k,16.3));
    c=mix(c,(cancel?vec3(.878)-k*.04:vec3(.0,.53,1.0)-k*.06)-lift,t*mask);
    return mix(c,cancel?TYPE:LG_WHITE,t*sWord(z,cancel?S_CANCEL:S_SAVE));
}
float sShareIcon(vec2 q) {
    vec2 u=vec2(q.x,abs(q.y));
    float dots=min(abs(length(q+vec2(3.0,0.0))-1.22),abs(length(u-vec2(2.9,3.05))-1.22));
    return max(sStroke(dots,.86),sLine(u,vec2(-1.93,.52),vec2(1.81,2.54),.84));
}
float sTrash(vec2 q) {
    float box=sStroke(lgBox(q-vec2(.0,.65),vec2(3.1,3.5),1.22),.8);
    box=max(box,sLine(q,vec2(-4.2,-2.82),vec2(4.2,-2.82),.8));
    box=max(box,sLine(q,vec2(-1.1,-4.1),vec2(1.1,-4.1),.8));
    return max(box,sLine(vec2(abs(q.x),q.y),vec2(.92,-.75),vec2(.92,2.2),.76));
}
float sHeart(vec2 q) {
    vec2 p=vec2(abs(q.x),q.y);
    float edge=length(p-vec2(1.85,-.91))-2.82;
    if(p.y>.98) edge=(p.x+p.y-4.92)*.7071;
    return sStroke(edge,.88);
}
float sDuplicate(vec2 p) {
    float front=lgBox(p-vec2(1.14,-1.0),vec2(3.13,3.21),1.4);
    float back=lgBox(p+vec2(1.14,-1.0),vec2(3.13,3.21),1.4);
    return max(sStroke(front,.88),sStroke(back,.88)*smoothstep(.1,1.0,front));
}
float sOpenMail(vec2 p) {
    float body=sStroke(lgBox(p-vec2(0.0,.87),vec2(4.44,3.38),1.36),.78);
    vec2 roof=vec2(abs(p.x),p.y);
    float flap=sLine(roof,vec2(0.0,.92),vec2(4.31,-1.17),.78);
    float cap=sLine(roof,vec2(.06,-4.23),vec2(4.31,-1.17),.78);
    return max(max(body*sMask(-2.25-p.y),flap),cap);
}
float sTag(vec2 p) {
    vec2 d=.7071*vec2(p.x+p.y,p.x-p.y);
    float tip=max(-d.x-5.35,(abs(d.y)-d.x-5.8)*.7071);
    float cut=max(tip,lgBox(d-vec2(-.1,0.0),vec2(5.12,3.14),1.3));
    return max(sStroke(cut,.81),sMask(length(p+vec2(1.8))-.72));
}
float sDownload(vec2 p) {
    vec2 side=vec2(abs(p.x),p.y);
    float tray=sStroke(lgBox(p-vec2(0.0,2.3),vec2(4.1,2.1),1.43),.79)*sMask(2.0-p.y);
    float down=sLine(side,vec2(.0,2.0),vec2(2.25,-.2),.84);
    return max(tray,max(down,sLine(p,vec2(.0,-4.36),vec2(.0,1.87),.84)));
}
float sMoveFolder(vec2 p) {
    float body=lgBox(p-vec2(.34,.85),vec2(4.36,3.5),1.5);
    float tab=lgBox(p+vec2(1.9,2.83),vec2(2.12,1.43),1.26);
    float box=sStroke(min(body,tab),.78)*sMask(min(-p.x-3.2,1.82-abs(p.y-.6)));
    return max(box,sArrow((p+vec2(1.37,-.63))*1.68,1.23));
}
vec3 sMenuItem(vec3 c,vec2 q,float j,bool sub,float alpha) {
    vec4 b=sMenuRect(SP);
    float id=(sub?20.0:14.0)+j;
    vec2 axis=b.xy+vec2(0.0,sMenuRow(SP,j));
    float width=b.z;
    if(sub) {width=SUBMENU.z;axis=SUBMENU.xy+vec2(0.0,(j-1.0)*27.0);}
    if(SP==8.0) {
        float visible=sat((SD.y-j*.06)/.22);
        alpha*=visible;
        axis.y+=4.08*(1.0-visible);
    }
    if(alpha<.001) return c;
    vec2 p=q-axis;
    if(abs(p.y)>17.3 || abs(p.x)>width*.5-3.0) return c;
    bool muted=SP==8.0 && j==3.0;
    bool red=(SP==13.0 || SP==14.0 || SP==2.0) && j==b.w-1.0 && !sub;
    bool on=id==sCursor() || (SP==13.0 && SS>.0 && id==17.0);
    vec3 ink=red?vec3(.848,.149,.129):TYPE;
    if(muted) ink=vec3(.58);
    float mask=sMask(lgBox(p,vec2(width*.5-5.0,12.8),9.4));
    if(SP==17.0) {
        mask=sMask(lgBox(p,vec2(width*.5-10.7,13.42),13.42));
        c=mix(c,TYPE,alpha*mask*(on?.147:.084)*smoothstep(.13,.64,sUnit(SD.y).y));
    } else if(on && !muted) c=mix(c,ink,alpha*mask*.083);
    if(red) c=mix(c,vec3(.77),alpha*sStroke(p.y+16.5,.62)*sMask(abs(p.x)-.5*width+14.0));
    if(abs(p.y)>14.2) return c;
    float x=-width*.5+14.0;
    vec2 icon=p-vec2(x+4.0,0.0);
    vec4 run;
    float mark=0.0;
    if(SP==8.0) run=stOption(j);
    else if(SP==17.0) {
        run=stTimes(j);
        icon.x-=9.0;
        mark=j<.5?sAlarmIcon(icon*1.08):(j<1.5?sNight(icon):sSunrise(icon));
        x+=26.0;
    } else if(SP==14.0) {
        run=stDrop(j);
        mark=j==0.0?sRename(icon):(j==1.0?sDuplicate(icon):(j==2.0?sShareIcon(icon):sTrash(icon)));
        x+=16.5;
    }
    else if(SP==2.0) {
        run=stAction(j);
        mark=j==0.0?sOpenMail(icon):(j==1.0?sTag(icon):(j==2.0?max(sBell(icon),sLine(icon,vec2(-4.3),vec2(4.3),.84)):sTrash(icon)));
        x+=16.5;
    } else {
        run=stMenu(j+(sub?5.0:0.0));
        if(!sub) {
            mark=j==.0?sHeart(icon):(j==1.0?sShareIcon(icon):(j==2.0?sDownload(icon):(j==3.0?sMoveFolder(icon):sTrash(icon))));
            x+=16.5;
            if(j==3.0) mark+=sChevron(p-vec2(width*.5-17.0,0.0));
        }
    }
    float soft=sub || SP==8.0?0.0:5.44*(1.0-alpha);
    if(SP==14.0 || SP==17.0) soft=3.74*(1.0-smoothstep(.0,1.0,sUnit(SD.y).y));
    mark*=1.0-smoothstep(.25,2.45,soft);
    vec2 label=p-vec2(x+run.z/6.0,0.0);
    c=mix(c,ink,alpha*sat(mark+sBlurWord(label,run,soft)));
    return c;
}
float sCategory(vec2 p,float layer) {
    if(max(abs(p.x),abs(p.y))>7.0) return 0.0;
    if(layer==0.0) {
        float box=lgBox(p,vec2(5.26),2.45);
        return max(sStroke(box,.80),sStroke(min(abs(p.x),abs(p.y)),.76)*sMask(box));
    }
    if(layer==1.0) {
        float d=lgBox(p-vec2(.0,.77),vec2(5.38,3.99),1.48);
        float tab=lgBox(p+vec2(2.8,2.84),vec2(2.58,1.68),1.42);
        return sStroke(min(d,tab),.84);
    }
    if(layer==2.0) {
        vec2 a=p+vec2(1.15,.0);
        float head=sStroke(length(a+vec2(.0,2.61))-1.96,.84);
        float shoulder=sStroke(lgBox(a-vec2(0.0,4.74),vec2(3.9,3.25),2.46),.84)*sMask(a.y-4.42);
        float other=sStroke(length(p-vec2(1.43,-2.45))-1.86,.8)*sMask(2.23-p.x);
        float side=sStroke(length(p-vec2(2.46,4.21))-2.69,.82)*sMask(3.63-p.x)*sMask(p.y-4.35);
        return max(max(head,shoulder),max(other,side));
    }
    float bolt=max(sLine(p,vec2(-.51,-5.23),vec2(3.0,-5.23),.82),
                   sLine(p,vec2(3.,-5.23),vec2(.83,-.85),.82));
    bolt=max(bolt,max(sLine(p,vec2(.83,-.85),vec2(3.94,-.85),.82),
                      sLine(p,vec2(3.94,-.85),vec2(-1.66,5.15),.82)));
    bolt=max(bolt,max(sLine(p,vec2(-1.66,5.15),vec2(-.67,.93),.82),
                      sLine(p,vec2(-.67,.93),vec2(-3.63,.93),.82)));
    return max(bolt,sLine(p,vec2(-3.63,.93),vec2(-.51,-5.23),.82));
}
float sLayerWidth(float i) {
    return i==0.0?46.5:(i==1.0?45.5:(i==2.0?54.0:57.0));
}
float sLayerOf(float id) {
    return id<6.0?0.0:(id<12.0?1.0:(id<16.0?2.0:3.0));
}
vec3 sChip(vec3 c,vec2 p,float layer,float alpha) {
    float width=sLayerWidth(layer);
    if(abs(p.y)>11.0 || p.x<-.8 || p.x>width+.8) return c;
    float pill=sMask(sPill(p,vec4(.5*width,.0,width,19.0)));
    c=mix(c,TYPE,alpha*(SH==38.0+layer?.15:.097)*pill);
    float mark=sCategory((p-vec2(10.24,.0))*1.38,layer);
    return mix(c,TYPE,alpha*sat(mark+sLeft(p-vec2(18.7,.0),stLayer(layer))));
}
vec3 sSearchInk(vec3 c,vec2 q) {
    vec2 p=q-vec2(0.0,sFieldDims().x);
    if(abs(p.x)>154.0 || p.y< -18.0) return c;
    float mask=mod(SD.y,16.0);
    float layer=mod(floor(SD.y/16.0),8.0)-1.0;
    float opened=mod(floor(SD.y/128.0),32.0)-1.0;
    float cursor=floor(SD.y/4096.0);
    if(p.y<16.6) {
        c=mix(c,GREY,sSearch(p+vec2(134.0,0.0)));
        float start=-123.0;
        if(layer>=0.0) {
            c=sChip(c,p-vec2(start,0.0),layer,1.0);
            start+=sLayerWidth(layer)+6.8;
        }
        if(!SHAS) {
            vec4 run=opened<0.0?S_SEARCH:stOpened(opened);
            vec2 u=p-vec2(start,0.0);
            float room=121.0-152.32*SS-start;
            float cover=sMask(max(-u.x,u.x-room));
            float label=sLeft(u,run);
            if(run.z/3.0>room) {
                float period=run.z/3.0+27.2;
                u.x+=mod(ST*29.92,period);
                label=sLeft(u,run)+sLeft(u-vec2(period,.0),run);
                cover*=smoothstep(0.0,9.5,min(p.x-start,room+start-p.x));
            }
            c=mix(c,vec3(.52),sat(label)*cover);
        }
        if((SHAS || layer>=0.0) && SS<.12) {
            vec2 end=p-vec2(134.0,0.0);
            float first=mod(SD.x,32.0);
            if(SH==37.0 || first>19.0) {
                c=mix(c,GREY,.7*sMask(length(end)-7.0));
                c=mix(c,LG_WHITE,sClose(end));
            } else c=mix(c,TYPE,sCategory(end,sLayerOf(first)));
        }
        for(int i=0;i<4;i++) {
            float id=float(i);
            float k=sat((sBud(id)-.70)/.29);
            if(k<.002) continue;
            vec2 u=(q-sPearl(id).xy)/(.4+.6*k);
            if(max(abs(u.x),abs(u.y))>12.0) continue;
            float icon=sCategory(u,id);
            if(k<.995) {
                vec2 v=vec2((1.0-k)*3.36,.0);
                icon=.24*icon+.19*(sCategory(u+v,id)+sCategory(u-v,id)+sCategory(u+v.yx,id)+sCategory(u-v.yx,id));
            }
            c=mix(c,TYPE,k*icon);
        }
    }
    if(p.y<14.8 || SO<.001) return c;
    float clip=sMask(sDist(q,sExpansion(),16.3)+.48);
    if(clip<.001) return c;
    c=mix(c,TYPE,clip*.116*sat(SO)*sStroke(p.y-16.65,.68)*sMask(abs(p.x)-140.5));
    if(mask>0.0) {
        float x=-143.5;
        for(int i=0;i<4;i++) {
            float id=float(i);
            if(mod(floor(mask/exp2(id)),2.0)<.5) continue;
            c=sChip(c,p-vec2(x,33.8),id,clip);
            x+=sLayerWidth(id)+4.0;
        }
    }
    if(mod(SD.x,32.0)>19.0) return mix(c,GREY,clip*sWord(p-vec2(.0,37.0),S_EMPTY));
    float y=p.y-21.08-(mask>0.0?25.84:.0);
    float id=31.0,row=0.0,height=29.92;
    for(int k=0;k<3;k++) {
        row=float(k);
        id=mod(floor(SD.x/exp2(5.0*row)),32.0);
        height=(id>=6.0 && id<16.0)?32.64:29.92;
        if(y<height) break;
        y-=height;
        id=31.0;
    }
    if(y<0.0 || id>19.0) return c;
    vec2 r=vec2(p.x,y-.5*height);
    if(row+14.0==cursor || (cursor<.5 && row==.0)) {
        c=mix(c,TYPE,clip*.102*sMask(lgBox(r,vec2(147.5,.5*height),10.2)));
    }
    float kind=sLayerOf(id);
    float icon=sCategory(r+vec2(131.0,.0),kind);
    float sub=0.0;
    if(kind==1.0 || kind==2.0) {
        sub=sLeft(r-vec2(-114.0,6.4),stContext(kind==1.0?0.0:id-11.0));
    }
    if(layer<0.0) sub+=sRight((r-vec2(138.0,0.0))*1.09,stLayer(kind))*.87;
    c=mix(c,GREY,clip*sat(sub)*.83);
    float title=sLeft(r-vec2(-114.0,(kind==1.0 || kind==2.0)?-5.7:.0),stSample(id));
    return mix(c,TYPE,clip*sat(icon+title));
}
vec3 sPopup(vec3 c,vec2 q) {
    if(SP==15.0) return sFoldInk(c,q);
    if(SP==2.0) c=sGroupInk(c,q);
    if(SP==8.0) {
        c=mix(c,TYPE,sLeft(q-vec2(-88.0,-19.1),S_DELIVERY));
    }
    if(SP==9.0) return sSearchInk(c,q);
    c=sTriggerInk(c,q);
    if(SP==18.0 || SO<.002) return c;
    if(SP==16.0) return sModal(c,q);
    float alpha=SP==2.0 || SP==8.0?SS:(SP==13.0?SD.y:sUnit(SD.y).x);
    vec4 b=sMenuRect(SP);
    vec4 sheet=sExpansion();
    if(alpha<.001) return c;
    vec2 size=vec2(b.z,sMenuHeight(SP));
    vec2 magnification=max(sheet.zw/size,vec2(.57));
    vec2 centre=sheet.xy;
    float corner=sPanelRadius();
    if(SP==8.0) {
        centre=b.xy;
        magnification=vec2(1.0);
    } else if(SP==13.0 || SP==2.0) {
        float zoom=1.0+.22*pow(1.0-sat((SO-.45)/.55),1.5);
        centre=b.xy+vec2(0.0,(zoom-1.0)*size.y*.5);
        magnification=vec2(zoom);
    } else if(SP==14.0 || SP==17.0) {
        // Fit a centred label box inside the moving glass's rounded corners.
        vec2 h=.5*sheet.zw;
        float a=max(1.0,dot(h,h)), v=corner*(h.x+h.y);
        float inset=(v-sqrt(max(0.0,v*v-a*(corner*corner-corner-.25))))/a;
        magnification*=1.0-clamp(inset,.0,.4)*(1.0-smoothstep(.80,.999,sUnit(SD.y).y));
    }
    vec2 p=(q-centre)/magnification+b.xy;
    alpha*=sMask(sDist(q,sheet,corner)+.5);
    if(SP==17.0) {
        float soft=3.74*(1.0-smoothstep(.0,1.0,sUnit(SD.y).y));
        c=mix(c,TYPE,alpha*sBlurWord((p-vec2(-84.2,-66.5))*1.22-vec2(S_WHEN.z/6.0,0.0),S_WHEN,soft*1.22));
        c=mix(c,GREY,alpha*sBlurWord(p-vec2(-84.2+S_REMIND1.z/6.0,-47.5),S_REMIND1,soft));
        c=mix(c,GREY,alpha*sBlurWord(p-vec2(-84.2+S_REMIND2.z/6.0,-32.5),S_REMIND2,soft));
    }
    for(int i=0;i<5;i++) {
        if(float(i)>=b.w) break;
        c=sMenuItem(c,p,float(i),false,alpha);
    }
    if(SP==13.0 && SS>.004) {
        vec4 sub=sSubmenu();
        vec2 a=(q-sub.xy)*SUBMENU.zw/sub.zw+SUBMENU.xy;
        for(int j=0;j<3;j++) c=sMenuItem(c,a,float(j),true,sat(SS));
    }
    return c;
}
