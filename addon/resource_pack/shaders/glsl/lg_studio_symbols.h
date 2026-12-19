// Specimen-space strokes; widths remain fractional at every UI scale.
float sPlay(vec2 q) {
    vec2 p=vec2(q.x,abs(q.y));
    float e=min(lgLine(p,vec2(-2.3,0.0),vec2(-2.3,2.7)),
                lgLine(p,vec2(-2.3,2.7),vec2(2.8,0.0)));
    if(p.x> -2.3 && p.y<(2.8-p.x)*.52941) e=-e;
    return sStroke(e-1.32,.84);
}
float sClock(vec2 q) {
    float hands=max(sLine(q,vec2(0.0,-2.7),vec2(0.0),.83),
                    sLine(q,vec2(0.0),vec2(1.5,1.1),.83));
    return max(sStroke(length(q)-4.25,.79),hands);
}
float sAlarmIcon(vec2 q) {
    vec2 p=vec2(abs(q.x),q.y);
    return max(sClock(q),max(sLine(p,vec2(2.65,-5.4),vec2(4.78,-3.67),.88),
                             sLine(p,vec2(2.8,3.2),vec2(3.9,4.6),.87)));
}
float sRestore(vec2 q) {
    float arc=sStroke(length(q)-4.17,.8)*step(-3.3,max(q.x,abs(q.y)-4.65));
    return max(arc,max(sLine(q,vec2(-3.8,-4.5),vec2(-3.8,-1.9),.8),
                       sLine(q,vec2(-3.8,-1.9),vec2(-1.3,-1.9),.8)));
}
float sMore(vec2 q) {
    return sMask(length(vec2(abs(abs(q.x)-1.65)-1.65,q.y))-.87);
}
float sArchive(vec2 q) {
    float box=sStroke(lgBox(q-vec2(0.0,1.1),vec2(3.62,2.91),.95),.76);
    float lid=sStroke(lgBox(q+vec2(0.0,2.7),vec2(4.2,1.12),.55),.76);
    return max(max(lid,box),sLine(q,vec2(-1.15,.1),vec2(1.15,.1),.77));
}
float sFlag(vec2 q) {
    float pole=sLine(q,vec2(-3.5,4.1),vec2(-3.5,-3.2),.82);
    q.y-=.67*sin(q.x*.89);
    return max(pole,sStroke(lgBox(q+vec2(.12,1.81),vec2(3.4,2.15),.78),.76));
}
float sMoon(vec2 q) {
    return sStroke(max(length(q)-4.32,4.42-length(q-vec2(3.1,-3.0))),.79);
}
float sNight(vec2 q) {
    float light=sMask(length(q-vec2(1.8,-1.7))-.63);
    float moon=sMoon(q*1.72);
    return max(light,max(moon,sStroke(length(q)-4.46,.72)));
}
float sSunrise(vec2 q) {
    vec2 p=vec2(abs(q.x),q.y);
    float rim=sStroke(length(p-vec2(.0,1.35))-2.45,.76)*sMask(p.y-1.1);
    float ray=max(sLine(p,vec2(3.0,-1.3),vec2(3.7,-1.95),.75),
                  sLine(p,vec2(4.0,1.0),vec2(4.78,1.0),.75));
    float arrow=max(sLine(p,vec2(.0,-4.6),vec2(.0,-2.4),.77),
                    sLine(p,vec2(.0,-4.6),vec2(1.08,-3.52),.76));
    float horizon=max(sLine(p,vec2(.0,2.25),vec2(4.67,2.25),.76),
                      sLine(p,vec2(.0,4.0),vec2(3.5,4.0),.76));
    return max(max(rim,ray),max(arrow,horizon));
}
float sSun(vec2 q) {
    vec2 p=abs(q);
    float a=sLine(p,vec2(0.0,3.85),vec2(0.0,5.0),.78);
    float b=sLine(p.yx,vec2(0.0,3.85),vec2(0.0,5.0),.78);
    float c=sLine(p,vec2(2.73),vec2(3.55),.8);
    return max(max(a,b),max(c,sStroke(length(q)-2.35,.82)));
}
float sSearch(vec2 q) {
    return max(sStroke(length(q+vec2(.8,.85))-3.6,.84),
               sLine(q,vec2(1.92,1.94),vec2(4.51,4.52),.96));
}
float sMail(vec2 q) {
    float body=sStroke(lgBox(q,vec2(5.0,4.14),1.82),.79);
    return max(body,sLine(vec2(abs(q.x),q.y),vec2(0.0,-.23),vec2(4.8,-2.65),.77));
}
float sBell(vec2 q) {
    vec2 p=vec2(abs(q.x),q.y);
    float cap=length(q+vec2(0.0,1.19))-3.2;
    float bell=abs(q.x)-3.2-.42*smoothstep(-1.19,1.34,q.y);
    float edge=mix(cap,max(bell,q.y-2.38),smoothstep(-1.30,-1.0,q.y));
    float ring=sStroke(length(q-vec2(0.0,2.59))-1.46,.85)*smoothstep(2.2,3.3,p.y);
    return max(sStroke(edge,.88),ring);
}
float sCrossRing(vec2 p) {
    float cross=max(sLine(p,vec2(-3.4,0.0),vec2(3.4,0.0),1.08),
                    sLine(p,vec2(0.0,-3.4),vec2(0.0,3.4),1.08));
    return max(cross,sStroke(length(p)-8.0,1.13));
}
float sCloud(vec2 p) {
    float d=lgBox(p-vec2(0.0,1.32),vec2(4.92,2.44),2.43);
    d=min(d,length(p+vec2(.73,1.04))-2.99);
    return sMask(min(d,length(p-vec2(1.71,-.34))-2.6));
}
// Glyph strips are indexed by a digit; clip each drum independently.
float sNumber(vec2 p,float v,float count,float pitch,bool padded) {
    float value=floor(v+.5);
    float i=floor(p.x/pitch+.5*count);
    if(i<0.0 || i>=count) return 0.0;
    float place=pow(10.0,count-1.0-i);
    if(!padded && place>1.0 && value<place) return 0.0;
    float digit=mod(floor(value/place+.0001),10.0);
    return sWord(p-vec2((i+.5-.5*count)*pitch,0.0),stDigit(digit));
}
