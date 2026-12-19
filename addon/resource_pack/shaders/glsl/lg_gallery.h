#include "lg_catalog.h"
// frame.w = page (2), accent (2), hover (7), active (7), persistent flags (6).
#define G_T EXTRA_VECTOR2
#define G_D EXTRA_VECTOR3
#define G_PAGE mod(EXTRA_VECTOR1.w,4.0)
#define G_THEME mod(floor(EXTRA_VECTOR1.w/4.0),4.0)
#define G_HOVER mod(floor(EXTRA_VECTOR1.w/16.0),128.0)
#define G_ID mod(floor(EXTRA_VECTOR1.w/2048.0),128.0)
#define G_FLAGS floor(EXTRA_VECTOR1.w/262144.0)
#define G_RUN (mod(G_FLAGS,2.0)>0.5)
#define G_DIAL (mod(floor(G_FLAGS/2.0),2.0)>0.5)
#define G_FAV (mod(floor(G_FLAGS/4.0),2.0)>0.5)
#define G_SAVED (mod(floor(G_FLAGS/8.0),2.0)>0.5)
#define G_RECORD (mod(floor(G_FLAGS/16.0),2.0)>0.5)
#define G_PLAY (G_FLAGS>=32.0)
#define G_NAV gTab(G_T.x)
#define G_TABS gTab(G_D.x)
#define G_RANGE gPair(G_D.y)
#define G_BUTTON gPair(G_T.y)
#define G_POS (gUnpack(G_T.z)/vec2(4.0,6.0)-32.0)
#define G_ACCENT gColor(G_THEME)
const float G_TAU=6.28318530718;
const vec3 G_INK=vec3(0.035,0.072,0.131);
const vec3 G_CLOUD=vec3(0.80,0.89,0.99);
const vec3 G_ICE=vec3(0.905,0.952,1.0);
vec2 gUnpack(float n) {return vec2(mod(n,4096.0),floor(n/4096.0));}
vec2 gPair(float n) {return (gUnpack(n)-512.0)/2560.0;}
vec2 gTab(float n) {return (gUnpack(n)-vec2(256.0,512.0))/vec2(1100.0,2560.0);}
float gFlag(float n,float k) {return mod(floor(n/k),2.0);}
vec3 gColor(float i) {
    if(i<0.5) return vec3(0.065,0.433,0.975);
    if(i<1.5) return vec3(0.527,0.305,0.972);
    if(i<2.5) return vec3(0.967,0.298,0.216);
    return vec3(0.005,0.617,0.495);
}
vec3 gBright(float i) {return mix(gColor(i),vec3(0.70,0.99,1.0),0.40);}
float gBox(vec2 p,vec4 b,float radius) {
    return lgBox(p-b.xy,b.zw*.5,min(radius,min(b.z,b.w)*.5));
}
float pill(vec2 p,vec4 b) {return gBox(p,b,999.0);}
float gStep(vec4 b,float n) {return (b.z-8.0)/n;}
vec2 gCenter(vec4 b,float n,float choice) {return b.xy+vec2(gStep(b,n)*(choice+.5-.5*n),0.0);}
float gChoice(vec2 p,vec4 b,float n) {
    return clamp(floor((p.x-b.x)/gStep(b,n)+n*.5),0.0,n-1.0);
}
vec4 gFold(float i) {
    float before=i==0.0?0.0:(i==1.0?G_D.y:G_D.y+G_D.z);
    float h=(i==0.0?G_D.y:(i==1.0?G_D.z:G_D.w))*104.0;
    return vec4(748.0,160.0+i*66.0+before*104.0+h*.5,328.0,52.0+h);
}
vec4 gLive() {return vec4(665.0,398.0,66.0,36.0);}
vec4 gDial() {return vec4(811.0,398.0,28.0,28.0);}
float gSegment(vec2 p,vec2 a,vec2 b,float w) {return stroke(lgLine(p,a,b),w);}
float gChevron(vec2 p) {return gSegment(vec2(p.x,abs(p.y)),vec2(-3.3,6.5),vec2(3.2,0.0),2.1);}
float gArrow(vec2 p) {
    return max(gSegment(p,vec2(-8.6,0.0),vec2(8.0,0.0),2.15),
               gSegment(vec2(p.x,abs(p.y)),vec2(1.3,6.8),vec2(8.1,0.0),2.15));
}
float gCheck(vec2 q) {
    return max(gSegment(q,vec2(-7.1,0.0),vec2(-2.3,4.8),2.4),
               gSegment(q,vec2(-2.3,4.8),vec2(7.1,-5.0),2.4));
}
float gClose(vec2 q) {return gSegment(abs(q),vec2(0.0),vec2(6.8),2.25);}
float gTime(vec2 q) {
    return max(stroke(length(q)-8.5,1.9),max(gSegment(q,vec2(0.0,-4.8),vec2(0.0),1.8),
                                              gSegment(q,vec2(0.0),vec2(3.5,2.1),1.8)));
}
float gRefresh(vec2 q) {
    float arc=stroke(length(q)-8.3,2.0)*step(0.0,max(q.x+6.0,abs(q.y+1.9)-3.8));
    return max(arc,max(gSegment(q,vec2(-9.5,-8.0),vec2(-9.5,-2.0),2.0),
                       gSegment(q,vec2(-9.5,-2.0),vec2(-3.6,-2.0),2.0)));
}
float gMark(vec2 q,bool plus) {
    float d=lgLine(q,vec2(-7.0,0.0),vec2(7.0,0.0));
    if(plus) d=min(d,lgLine(q,vec2(0.0,-7.0),vec2(0.0,7.0)));
    return stroke(d,2.2);
}
