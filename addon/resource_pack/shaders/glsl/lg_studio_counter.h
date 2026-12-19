// glass-counter.tsx. Each column advances on an independent clock. Atlas
// levels reproduce the changing blur of the digit and its two neighbours.
float sCounterGlyph(vec2 p,float digit,float sigma) {
    if(sigma<.02) return sWord(p,stWheel(digit));
    float soft=sLabel(p,stBlur0(digit));
    if(sigma<2.0) return mix(sWord(p,stWheel(digit)),soft,sigma*.5);
    return mix(soft,sLabel(p,stBlur1(digit)),sat((sigma-2.0)/4.25));
}
float sColumn(vec2 q,float bits,float target,bool large) {
    float pos=mod(bits,2048.0)/200.0;
    float spread=mod(floor(bits/2048.0),32.0)/31.0;
    float land=floor(bits/65536.0);
    vec2 p=large?q*vec2(1.045,1.0):q*vec2(4.73,4.7);
    if(abs(p.x)>21.0 || abs(p.y)>32.0) return 0.0;
    if(land>254.5 || (land<.5 && spread<.001)) {
        return sWord(p,stWheel(mod(floor(pos+.5),10.0)));
    }
    float coverage=0.0;
    for(int i=-1;i<=2;i++) {
        float number=floor(pos)+float(i);
        float d=number-pos;
        float dist=abs(d);
        if(dist>=1.8) continue;
        float digit=mod(number,10.0);
        float a=min(dist*.872664626,1.57079633);
        float face=(cos(a)-.64278761)/.35721239;
        float scale=.7+(.3-.1*spread)*face;
        float y=-sign(d)*31.225*sin(a);
        float alpha=dist<=1.0?1.0-.83*dist:.17*(1.8-dist)/.8;
        alpha*=1.0-(1.0-spread)*sat((dist-.3)*2.0);
        float blur=mix(1.932,large?6.27:3.08,min(1.0,dist))*spread;
        if(land>.5 && digit==target) {
            float t=(land-1.0)/300.0;
            float f=smoothstep(0.0,.1,t);
            float sn=sat((t-.1)/.74);
            float wave=exp(-3.0*sn)*cos(9.424778*sn)*(1.0-sn);
            y=y*(1.0-smoothstep(0.0,.3146,t))-5.75*f*wave;
            scale=mix(scale,1.0-(sn<.16667?.06:.03/.273124)*wave,f);
            alpha=mix(alpha,1.0,f);
        }
        if(alpha<.001 || scale<.1) continue;
        float mark=sCounterGlyph((p-vec2(0.0,y))/scale,digit,blur);
        coverage+=(1.0-coverage)*mark*alpha;
    }
    return coverage;
}
float sRolling(vec2 q,bool large) {
    float key=mod(EXTRA_VECTOR2.w,4.0);
    float count=large?(key==0.0?2.0:(key==3.0?4.0:3.0)):EXTRA_VECTOR2.z;
    float value=large?(key==0.0?84.0:(key==1.0?521.0:(key==2.0?214.0:2480.0))):EXTRA_VECTOR2.w;
    float pitch=large?26.55:6.04;
    float gap=large && key!=2.0?9.75:0.0;
    float split=key==1.0?2.0:1.0;
    float left=large?-15.0-(pitch*count+gap)*.5:143.4-count*pitch;
    float ink=0.0;
    for(int i=0;i<4;i++) {
        float j=float(i);
        if(j>=count) break;
        float x=left+(j+.5)*pitch+(j>=split?gap:0.0);
        if(abs(q.x-x)>.54*pitch+3.0) continue;
        float bits=i==0?SD.x:(i==1?SD.y:(i==2?SD.z:SD.w));
        float digit=mod(floor(value/pow(10.0,count-j-1.0)+.0001),10.0);
        ink+=sColumn(q-vec2(x,0.0),bits,digit,large);
    }
    if(gap>0.0) {
        bool comma=key==3.0;
        vec2 mark=q-vec2(left+pitch*split+gap*.5,comma?16.8:13.6);
        ink+=sWord(mark,comma?S_THOUSANDS:S_DECIMAL);
    }
    return sat(ink);
}
vec3 sSegments(vec3 c,vec2 q) {
    if(q.y>20.0) {
        vec2 dims=sUnpack(EXTRA_VECTOR2.z);
        float x=(dims.x-2048.0)/12.0;
        float k=floor(EXTRA_VECTOR2.w/4.0)/256.0;
        vec2 v=q-vec2(x,50.0);
        float mask=sMask(lgBox(v,max(vec2(.1),vec2(dims.y/64.0,15.2)*k),15.2*k));
        for(int i=0;i<4;i++) {
            vec2 p=q-vec2(sTab(float(i)),50.0);
            c=mix(c,TYPE,sWord(p,stTab(float(i)))*mask*(1.0-sat(SA)));
        }
        return c;
    }
    float item=mod(EXTRA_VECTOR2.w,4.0);
    if(abs(q.y+42.0)<28.0) {
        float width=item==0.0?62.85:(item==1.0?89.4:(item==2.0?79.65:115.95));
        c=mix(c,TYPE,sRolling(q+vec2(0.0,42.0),true));
        c=mix(c,vec3(.44),sWord(q-vec2(width*.5+3.0,-32.0),S_KM));
    }
    return mix(c,GREY,sWord(q,stDistance(item)));
}
