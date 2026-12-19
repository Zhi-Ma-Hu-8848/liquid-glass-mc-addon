#include "fragmentVersionCentroidUV.h"
#include "uniformMacro.h"

// frame: top-left framebuffer origin, framebuffer pixels/CSS px, signed control/options
// tune: sliding tab position, lens pressure, range value in [0,1], range pressure
uniform highp vec4 EXTRA_VECTOR1;
uniform highp vec4 EXTRA_VECTOR2;
uniform highp vec4 EXTRA_VECTOR3;
uniform highp vec4 EXTRA_VECTOR4;
#define LG_ORIGIN EXTRA_VECTOR1.xy
#define LG_DPR max(EXTRA_VECTOR1.z,0.001)
#define LG_PINNED (EXTRA_VECTOR1.w<0.0)
#define LG_TAB EXTRA_VECTOR2.x
#define LG_LENS EXTRA_VECTOR2.y
#define LG_VALUE EXTRA_VECTOR2.z
#define LG_SLIDE EXTRA_VECTOR2.w

const vec3 LG_WHITE = vec3(1.0);
const vec3 LG_DARK = vec3(0.047,0.086,0.136);
const vec3 LG_BLUE = vec3(0.196078,0.568627,1.0);
const float LG_W = 352.0;
const float LG_H = 156.0;
const vec2 LG_CARD = vec2(176.0,78.0);
const vec2 LG_CLOSE = vec2(328.0,196.0);
const vec2 LG_RESET = vec2(24.0,316.0);
const vec2 LG_COORDS = vec2(84.0,316.0);
const vec2 LG_PIN = vec2(236.0,316.0);
const float LG_TAB_W = 284.0/3.0;
const float LG_TRACK_X = 68.0;
const float LG_TRACK_LENGTH = 214.0;

float sat(float v) {return clamp(v,0.0,1.0);}
vec2 lgExtent() {
    // This is the previous input, which is full size only in under/ink.
    return max(vec2(1.0),EXTRA_VECTOR4.xy);
}
vec2 lgLocal(vec2 extent) {
    return (vec2(gl_FragCoord.x,extent.y-gl_FragCoord.y)-LG_ORIGIN)/LG_DPR;
}
float lgBox(vec2 d, vec2 b, float r) {
    vec2 q=abs(d)-b+r;
    return length(max(q,vec2(0.0)))+min(max(q.x,q.y),0.0)-r;
}
float lgLine(vec2 p, vec2 a, vec2 b) {
    vec2 v=b-a;
    return length(p-a-v*sat(dot(p-a,v)/max(dot(v,v),0.00001)));
}
float aaMask(float d) {
    float edgeWidth=0.64/LG_DPR;
    return 1.0-smoothstep(-edgeWidth,edgeWidth,d);
}
float stroke(float d,float w) {return aaMask(abs(d)-0.5*w);}
float lgTabX(float i) {return 4.0+(i+0.5)*LG_TAB_W;}
float lgFrostTab() {return smoothstep(0.0,1.0,1.0-abs(LG_TAB-1.0));}
float lgDarkTab() {return smoothstep(1.0,2.0,LG_TAB);}
