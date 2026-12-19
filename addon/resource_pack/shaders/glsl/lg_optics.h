LAYOUT_BINDING(0) uniform highp sampler2D TEXTURE_0;
LAYOUT_BINDING(3) uniform highp sampler2D TEXTURE_3;
LAYOUT_BINDING(4) uniform highp sampler2D TEXTURE_4;
LAYOUT_BINDING(5) uniform highp sampler2D TEXTURE_5;
LAYOUT_BINDING(6) uniform highp sampler2D TEXTURE_6;
LAYOUT_BINDING(7) uniform highp sampler2D TEXTURE_7;

#include "lg_levels.h"
vec3 lgWide(vec2 st,float level) {
    vec3 box=lgRegion(level,EXTRA_VECTOR4.xy);
    vec2 texel=clamp(st*box.yz,vec2(0.5),box.yz-0.5);
    return texture2D(TEXTURE_0,(texel+vec2(box.x,0.0))/EXTRA_VECTOR4.xy).rgb;
}
// Linear interpolation of adjacent mip levels. Level 0 includes both rails.
// Slots 3..7 hold levels 0..4, slot 0 holds the atlas of levels 5..9.
vec3 lgPyramid(vec2 st,float lod) {
    if (lod<=0.0) return texture2D(TEXTURE_3,st).rgb;
    if (lod<1.0) return mix(texture2D(TEXTURE_3,st).rgb,texture2D(TEXTURE_4,st).rgb,lod);
    if (lod<2.0) return mix(texture2D(TEXTURE_4,st).rgb,texture2D(TEXTURE_5,st).rgb,lod-1.0);
    if (lod<3.0) return mix(texture2D(TEXTURE_5,st).rgb,texture2D(TEXTURE_6,st).rgb,lod-2.0);
    if (lod<4.0) return mix(texture2D(TEXTURE_6,st).rgb,texture2D(TEXTURE_7,st).rgb,lod-3.0);
    if (lod<5.0) return mix(texture2D(TEXTURE_7,st).rgb,lgWide(st,5.0),lod-4.0);
    float k=min(8.0,floor(lod));
    return mix(lgWide(st,k),lgWide(st,k+1.0),sat(lod-k));
}
#include "lg_engine.h"

void lgInit(vec2 c,vec2 halfSize,float unit,float corner,float pc) {
    uUnit=LG_DPR*unit;
    uDevicePx=1.0/uUnit;
    uCssPx=1.0/unit;
    uCenter=(LG_ORIGIN+c*LG_DPR)/uUnit;
    uHalf=halfSize/unit;
    float radius=min(corner,min(halfSize.x,halfSize.y)-0.5)/unit;
    uCorners=vec4(radius);
    uFieldCorners=uCorners;
    uBodyX=0.0;
    uBand=0.0;
    uDrop=vec3(0.0);
    uLightDir=vec2(0.0,-1.0);
    uLightMix=0.0;
    uSurface=LG_DARK;
    uTextured=1.0;
    uColor=vec3(0.035,0.070,0.115);
    uBorder=LG_WHITE;
    uBorderWidth=0.95/unit;
    uBorderAlpha=0.32;
    uOutline=vec4(0.0);
    uOutlineWidth=0.0;
    uBevel=mix(120.0*0.42,62.0,pc);
    uRefract=mix(44.0,37.0,pc);
    uMag=0.0;
    uDisp=0.12;
    uBlurCenter=0.35;
    uBlurEdge=2.2;
    uBlurShift=log2(max(uUnit/2.27,0.001));
    uFrost=0.43;
    uFrostBlur=0.0;
    uFrostMix=1.0;
    uSaturation=1.0;
    uBendCurve=1.6;
    uEdgeBand=0.35;
    uRadial=vec2(0.0);
    uBezel=vec4(0.0,0.0,1.0,0.0);
    uBezelShine=0.0;
    uGlow=vec4(0.0);
    uLight=vec4(0.0);
    uShadow=0.12*mix(0.55,1.0,pc);
    uShadowSoft=34.0*mix(0.6,1.0,pc);
    uShadowOffset=22.0*mix(0.5,1.0,pc);
}

void lgLighting(float strength, float reflectHeight) {
    uRim=0.55*strength;
    uCaustic=0.08*strength;
    uInner=0.10*strength;
    uTopRefl=0.3*strength;
    uTopBase=0.02*strength;
    uFresnel=0.02;
    float clear=sat((1.0-uFrost)/0.4)*uTextured;
    float reflected=strength*clear*step(0.01,reflectHeight);
    float reach=reflectHeight>0.0 ? clamp(reflectHeight*0.55,24.0,96.0)*uCssPx : 0.0;
    float depth=0.58*max(uCssPx,min(min(uHalf.x,uHalf.y),reach>0.0?reach:1e6));
    uMirror=vec4(reflected,0.7*reflected,depth,0.65);
    uSoft=reach;
    uReach=reach;
    uBounce=vec2(0.6,clear);
}

