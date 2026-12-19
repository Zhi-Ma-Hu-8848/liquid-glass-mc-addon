// Exact box coverage of a destination cell, in source texel units.
// A pair of taps [i,i+1] with a partial texel at either edge is a single
// bilinear fetch. Odd sizes must not degenerate to one tap at the centre.
vec2 lgPairArea(float i,float begin,float end) {
    float a=clamp(min(i+1.0-begin,end-i),0.0,1.0);
    float b=clamp(end-i-1.0,0.0,1.0);
    return vec2(i+0.5+b/max(a+b,0.00001),a+b);
}
vec3 lgArea(vec2 pixel,vec2 target,vec2 source) {
    if (all(equal(source,target*2.0))) {
        return texture2D(TEXTURE_0,(pixel+0.5)/target).rgb;
    }
    vec2 lo=pixel*source/target;
    vec2 hi=(pixel+1.0)*source/target;
    vec2 first=floor(lo);
    vec3 sum=vec3(0.0);
    for (int j=0;j<LG_PAIRS;j++) {
        float y=first.y+2.0*float(j);
        if (y>=hi.y) break;
        vec2 sy=lgPairArea(y,lo.y,hi.y);
        for (int i=0;i<LG_PAIRS;i++) {
            float x=first.x+2.0*float(i);
            if (x>=hi.x) break;
            vec2 sx=lgPairArea(x,lo.x,hi.x);
            sum+=texture2D(TEXTURE_0,vec2(sx.x,sy.x)/source).rgb*(sx.y*sy.y);
        }
    }
    return sum/((hi.x-lo.x)*(hi.y-lo.y));
}
