// The final small render target has the same size as level 4. Lay out levels
// 5-9 in a row. Each rectangle is in pixel coordinates, origin at bottom left.
// Sharing this function keeps the packing and the sampling identical on odd sizes.
vec3 lgRegion(float level,vec2 total) {
    vec2 size=floor(total*0.5);
    float left=0.0;
    for (int i=5;i<9;i++) {
        if (float(i)>=level) break;
        left+=size.x;
        size=floor(size*0.5);
    }
    return vec3(min(left,total.x-1.0),max(size,vec2(1.0)));
}
