// Tabular glyphs. A wheel only turns when its less significant places carry.
float gWidth(float v) {
    return v>=999.5?4.0:(v>=99.5?3.0:(v>=9.5?2.0:1.0));
}
float gNumber(vec2 p,float value,float count,float points,bool rolling) {
    if(abs(p.y)>points*.61) return 0.0;
    vec2 q=p*(36.0/points);
    float slot=floor(q.x/21.0+count*.5);
    if(slot<0.0 || slot>=count) return 0.0;
    q.x-=21.0*(slot+.5-count*.5);
    float power=pow(10.0,count-slot-1.0);
    float n=floor(value/power+.000001);
    float delta=rolling?sat(value-(n+1.0)*power+1.0):0.0;
    vec2 d=q+vec2(0.0,delta*38.0);
    float digit=mod(n,10.0);
    float a=gDigit(d,digit);
    if(points<30.0) {
        vec2 z=vec2(.23*36.0/points/LG_DPR);
        a=.25*(gDigit(d+z,digit)+gDigit(d-z,digit)+gDigit(d+vec2(-z.x,z.y),digit)+gDigit(d+vec2(z.x,-z.y),digit));
    }
    if(delta>.001) a+=gDigit(q-vec2(0.0,(1.0-delta)*38.0),mod(n+1.0,10.0));
    return sat(a)*(1.0-smoothstep(17.0,21.0,abs(q.y)));
}
float gTimeString(vec2 q,float minutes,float points) {
    float offset=points*.794;
    float a=gNumber(q+vec2(offset,0.0),floor(minutes/60.0),2.0,points,false);
    a+=gNumber(q-vec2(offset,0.0),mod(minutes,60.0),2.0,points,false);
    a+=aaMask(length(vec2(q.x,abs(q.y)-points*.156))-points*.061);
    return sat(a);
}
float gPin(vec2 q) {
    vec2 d=vec2(abs(q.x),q.y);
    float cap=length(q+vec2(0.0,2.8))-6.8;
    return max(max(stroke(cap,1.9)*step(q.y,1.1),gSegment(d,vec2(5.83,.71),vec2(0.0,9.7),1.9)),
               aaMask(length(q+vec2(0.0,2.8))-2.45));
}
float gHeart(vec2 p,bool filled) {
    vec2 q=vec2(abs(p.x),p.y);
    float d=length(q-vec2(4.45,-3.35))-5.3;
    if(q.y>.39) d=(q.x+q.y-8.6)*.707107;
    if(filled) return aaMask(d-.58);
    return stroke(d,1.9);
}
float gSearch(vec2 q) {
    return max(stroke(length(q+vec2(2.0))-7.4,2.0),gSegment(q,vec2(3.7),vec2(9.0),2.35));
}
float gBell(vec2 q) {
    float top=stroke(length(vec2(q.x,min(0.0,q.y+1.8)))-6.75,1.95)*step(q.y,2.0);
    return max(max(top,gSegment(vec2(abs(q.x),q.y),vec2(6.75,1.7),vec2(8.6,5.5),1.95)),
               max(gSegment(q,vec2(-8.5,5.5),vec2(8.5,5.5),1.95),gSegment(q,vec2(-1.6,8.9),vec2(1.6,8.9),2.15)));
}
float gSliders(vec2 q) {
    if(q.y>0.0) q=-q;
    float r=length(q-vec2(-3.7,-4.7));
    return max(stroke(r-2.65,1.88),step(2.3,r)*gSegment(q,vec2(-9.0,-4.7),vec2(9.0,-4.7),1.8));
}
vec3 gDot(vec3 c,vec2 q,float i,float r) {
    float d=length(q)-r;
    c=mix(c,gColor(i)*(.92-.21*q.y/r),aaMask(d));
    return mix(c,LG_WHITE,.69*stroke(d+.35,1.0));
}
vec3 gTabsInk(vec3 col,vec2 p,vec4 b,vec2 state,float branch) {
    float n=branch==0.0?4.0:3.0;
    float inLens=aaMask(lgBox(p-gCenter(b,n,state.x),vec2(.5*gStep(b,n),20.0),20.0));
    return mix(col,G_INK,gLabel(p,b,branch)*inLens*(1.0-sat(state.y)));
}
vec3 gHeading(vec3 c,vec2 p,float x,float y,float width,vec4 cn,vec4 en) {
    if(abs(p.y-y)>15.0 || p.x<x-2.0 || p.x>x+width+2.0) return c;
    float a=leading(p-vec2(x,y),cn);
    float b=trailing(p-vec2(x+width,y+1.0),en);
    return mix(mix(c,LG_WHITE,a),G_CLOUD,.85*b);
}
float gRule(vec2 p,float x,float y,float w) {
    return aaMask(lgBox(p-vec2(x+w*.5,y),vec2(w*.5,.46),.46));
}
float gSplit(vec2 p,float x,float y) {
    return aaMask(lgBox(p-vec2(x,y),vec2(.5,10.5),.5));
}
vec3 gDivider(vec3 c,vec2 p,float x,float y) {
    return mix(c,LG_WHITE,.29*gSplit(p,x,y));
}
