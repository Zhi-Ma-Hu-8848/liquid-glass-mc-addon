#include "lg_studio_layout.h"
// 24-bit exact integer: page 5 / hover 6 / press target 6 / group 3 / layer flags 4.
#define SP mod(EXTRA_VECTOR1.w,32.0)
#define SH mod(floor(EXTRA_VECTOR1.w/32.0),64.0)
#define SI mod(floor(EXTRA_VECTOR1.w/2048.0),64.0)
#define SF mod(floor(EXTRA_VECTOR1.w/131072.0),8.0)
#define SB floor(EXTRA_VECTOR1.w/1048576.0)
#define ST EXTRA_VECTOR2.x
#define SD EXTRA_VECTOR3
#define SO (sUnit(EXTRA_VECTOR2.w).x)
#define SS (sUnit(EXTRA_VECTOR2.w).y)
#define SW (sUnit(EXTRA_VECTOR2.y).x)
#define SA (sUnit(EXTRA_VECTOR2.y).y)
#define SPOS ((sUnpack(EXTRA_VECTOR2.z)-2048.0)/6.0)
#define SEDIT (mod(floor(SB/4.0),2.0)>.5)
#define SHAS (SB>=8.0)
const vec3 PAPER=vec3(243.0,240.0,233.0)/255.0;
const vec3 IVORY=vec3(255.0,253.0,248.0)/255.0;
const vec3 CANVAS=vec3(236.0,236.0,238.0)/255.0;
const vec3 HAIR=vec3(221.0,215.0,203.0)/255.0;
const vec3 INK=vec3(20.0,19.0,16.0)/255.0;
const vec3 STONE=vec3(123.0,118.0,108.0)/255.0;
const vec3 TYPE=vec3(24.0,24.0,26.0)/255.0;
const vec3 GREY=vec3(.31,.31,.32);
const vec3 BLUE=vec3(.196,.569,1.0);
const vec3 ORANGE=vec3(.996,.412,0.0);
const float PI2=6.28318530718;
vec2 sUnpack(float v) {return vec2(mod(v,4096.0),floor(v/4096.0));}
vec2 sUnit(float v) {return (sUnpack(v)-512.0)/2560.0;}
float sDist(vec2 p,vec4 box,float r) {
    return lgBox(p-box.xy,.5*box.zw,min(r,.5*min(box.z,box.w)));
}
float sPill(vec2 p,vec4 box) {return sDist(p,box,999.0);}
float sMask(float d) {return aaMask(d*SZ);}
float sStroke(float d,float w) {return sMask(abs(d)-w*.5);}
float sLine(vec2 p,vec2 a,vec2 b,float w) {return sStroke(lgLine(p,a,b),w);}
float sDown(float id) {return SI==id?SA:0.0;}
float sHover(float id) {return SI==id?SW:0.0;}
float sSwell(float id) {return 1.0+.045*sHover(id)+.083*sDown(id);}
vec4 sSize(vec4 b,float id) {
    return vec4(b.xy,b.zw*sSwell(id));
}
bool sLongMenu() {return SP==2.0 || SP==8.0 || SP==13.0;}
// The first accordion panel has a third line. Make space around the
// middle of the list as it grows, leaving the outside controls fixed.
float sFoldMargin() {return SP==15.0?7.6*sUnit(SD.x).x:0.0;}
float sBottom() {
    return sLongMenu() && (SO>.001 || SS>.001)?201.0:130.4+sFoldMargin();
}
vec4 sGroup(float i) {
    float left=-125.0-18.0*SD.x-23.0*SD.y;
    float a=27.0+36.0*SD.x;
    float b=27.0+46.0*SD.y;
    float y=0.0;
    if(i==1.0) return vec4(left+a*.5,y,a,27.0);
    left+=a+6.0;
    if(i==2.0) return vec4(left+70.0,y,140.0,27.0);
    left+=146.0;
    if(i==4.0) return vec4(left+b*.5,y,b,27.0);
    return vec4(left+b+22.7,y,32.6,27.0);
}
vec4 sAction() {
    bool wave=SP==4.0;
    float u=sat(SD.w/.3);
    float progress=SD.y>1.5?1.0:(SD.y>.5?1.0-pow(1.0-u,4.3):pow(1.0-u,4.3));
    float merged=wave?76.6:104.5;
    if(SD.y>1.5) merged-=wave?13.0:4.5;
    float height=wave?32.6:36.4;
    vec2 size=vec2(mix(wave?110.0:191.3,merged,progress),height);
    size=size*(1.0+.08*SA)+height*.16*vec2(SW,SO);
    return vec4(0.0,wave?0.0:-16.7,size);
}
float sActionPull(vec4 b) {
    return min(b.z-b.w,b.w*1.25*clamp(1.0-SD.x,0.0,1.035));
}
float sActionGlow() {
    return SS;
}
float sDiscSwelling() {
    return 1.0+.12*clamp(SA,-.12,1.15);
}
vec2 sDiscAxes() {
    return sUnit(SD.w)*sDiscSwelling();
}
vec4 sTrigger() {
    if(SP==2.0) return sGroup(5.0);
    if(SP==8.0) {
        vec2 state=sUnit(SD.x);
        float hold=state.x*smoothstep(.0,.6,SO);
        float push=(1.0-smoothstep(.04,.58,SO))*(3.7*sHover(1.0)+4.0*sDown(1.0));
        vec2 sway=vec2(3.2,-2.0)*state.y+vec2(-1.5,1.0)*hold;
        return vec4(0.0,9.5+4.08*hold,vec2(174.0,32.6)+1.36*sway+push);
    }
    if(SP==9.0) return vec4(0.0,0.0,303.0,32.0);
    if(SP==13.0) return vec4(0.0,0.0,32.0,32.0);
    if(SP==14.0) return vec4(0.0,0.0,88.6,32.6);
    if(SP==16.0) return vec4(0.0,0.0,SD.x>.5?164.0:118.0,32.0);
    if(SP==17.0) return vec4(0.0,0.0,SD.x,32.6);
    return vec4(0.0,0.0,81.0,32.0);
}
float sPanelRadius() {return floor(SD.w/2048.0)/32.0;}
float sChoice() {return mod(floor(SD.w/64.0),32.0)-1.0;}
float sCursor() {return mod(SD.w,64.0);}
vec4 sSubmenu() {
    vec2 origin=vec2(SUBMENU.x-.5*SUBMENU.z,120.9);
    float k=.97+.03*sat(SS);
    return vec4(origin+(SUBMENU.xy-origin)*k,SUBMENU.zw*k);
}
vec2 sFieldDims() {
    vec2 b=sUnpack(EXTRA_VECTOR2.z);
    return vec2((b.x-2048.0)/16.0,b.y/16.0);
}
float sBud(float i) {
    return i==0.0?sUnit(SD.z).x:(i==1.0?sUnit(SD.z).y:(i==2.0?sUnit(SD.w).x:sUnit(SD.w).y));
}
vec4 sPearl(float i) {
    float k=sBud(i);
    float side=32.6*mix(.35,1.0,smoothstep(0.0,.55+i*.05,k));
    return vec4(21.46+i*19.04*(1.0+min(k,1.06)),sFieldDims().x,side,side);
}
vec4 sExpansion() {
    if(SP==16.0) return vec4(0.0,0.0,vec2(305.0,153.0)*SD.y);
    if(SP==9.0) {
        vec2 dims=sFieldDims();
        return vec4(-76.16*SS,dims.x+.5*dims.y-16.3,303.0-152.32*SS,dims.y);
    }
    return vec4((sUnpack(EXTRA_VECTOR2.z)-2048.0)/8.0,sUnpack(SD.z)/12.0);
}
float sFoldOpen(float i) {
    vec2 pairA=sUnit(SD.x),pairB=sUnit(SD.y);
    if(i<2.0) return i==0.0?pairA.x:pairA.y;
    return i==2.0?pairB.x:(i==3.0?pairB.y:sUnit(SD.z).x);
}
float sFoldAlpha(float i) {
    if(i<3.0) return (mod(floor(SD.w/exp2(3.0+7.0*i)),128.0)-63.0)/63.0;
    return 2.0*(i==3.0?sUnit(SD.z).y:SS)-1.0;
}
vec4 sFold(float i) {
    float total=0.0,before=0.0;
    for(int j=0;j<5;j++) {
        float e=sFoldOpen(float(j))*(sFoldHeight(float(j))-38.0);
        total+=e;
        if(float(j)<i) before+=e;
    }
    float k=sFoldOpen(i);
    float w=mix(sFoldWidth(i),271.7,k);
    float h=mix(38.0,sFoldHeight(i),k);
    float y=(i-2.0)*46.2+before+.5*(h-38.0-total);
    return vec4(-144.0+.5*w,y,w,h);
}
vec4 sFoldKey(float i) {
    return vec4(i==2.0?vec2(172.5,-109.0):vec2(-172.5,i==0.0?-19.0:19.0),vec2(22.0));
}
vec4 sQuick(float i) {
    if(i==0.0) return vec4(-89.0,76.0,64.0,21.5);
    if(i==1.0) return vec4(-8.0,76.0,88.0,21.5);
    return vec4(82.0,76.0,80.0,21.5);
}
float sTab(float i) {
    if(i<1.0) return mix(-83.1,-31.5,i);
    if(i<2.0) return mix(-31.5,26.7,i-1.0);
    return mix(26.7,81.5,i-2.0);
}
float sTabWidth(float i) {
    if(i<1.0) return mix(43.8,53.3,i);
    if(i<2.0) return mix(53.3,56.9,i-1.0);
    return mix(56.9,46.8,i-2.0);
}
float sTrace(vec2 p,vec2 a,vec2 b,vec2 c,float width,float amount) {
    if(amount<=.003) return 0.0;
    float joint=length(b-a)/(length(b-a)+length(c-b));
    float t=sat(amount/joint);
    float first=sLine(p,a,mix(a,b,max(.001,t)),width);
    if(amount<=joint) return first;
    return max(first,sLine(p,b,mix(b,c,max(.001,sat((amount-joint)/(1.0-joint)))),width));
}
vec2 sSwitch() {return vec2(-46.9+(SD.x-.5)*47.0*(.76*28.0/60.0),0.0);}
vec2 sBox(bool upper) {return vec2(-56.5,upper?-14.5:14.5);}
vec2 sThumb() {return vec2(62.5+146.0*SD.x,41.0);}
vec4 sCards(bool left) {
    return left?vec4(-93.0,0.0,119.0,119.0):vec4(67.0,0.0,174.0,119.0);
}
float sArrow(vec2 p,float width) {
    return max(sLine(p,vec2(-5.3,0.0),vec2(5.0,0.0),width),
               sLine(vec2(p.x,abs(p.y)),vec2(.5,4.5),vec2(5.0,0.0),width));
}
float sRename(vec2 q) {
    vec2 p=vec2(abs(q.x),q.y);
    float top=sLine(p,vec2(0.0,-4.5),vec2(2.78,-1.0),.82);
    float bar=sLine(p,vec2(2.78,-1.0),vec2(2.78,4.1),.82);
    bar=max(bar,sLine(q,vec2(-2.7,-1.0),vec2(2.7,-1.0),.82));
    return max(top,max(bar,sLine(q,vec2(0.0,-1.0),vec2(0.0,4.1),.82)));
}
float sTick(vec2 p) {
    return max(sLine(p,vec2(-4.6,-.2),vec2(-1.2,3.1),1.55),
               sLine(p,vec2(-1.2,3.1),vec2(4.9,-3.3),1.55));
}
float sClose(vec2 p) {return sLine(abs(p),vec2(0.0),vec2(3.3),1.1);}
float sChevron(vec2 p) {return sLine(vec2(p.x,abs(p.y)),vec2(-1.35,2.7),vec2(1.35,0.0),.93);}
