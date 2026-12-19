// Generated from liquidglass/studio.py. Positions in design units.
const float SZ=1.666666667;
const vec2 SC=vec2(420.0,344.0);
const float SHEADER=56.0;
vec4 sFilter(float i) {
    if(i<0.5) return vec4(36.0,72.0,0.0,21.0);
    if(i<1.5) return vec4(136.0,112.0,0.0,5.0);
    if(i<2.5) return vec4(256.0,112.0,5.0,12.0);
    if(i<3.5) return vec4(376.0,112.0,12.0,16.0);
    if(i<4.5) return vec4(496.0,112.0,16.0,19.0);
    return vec4(608.0,96.0,19.0,21.0);
}
vec4 sMenuRect(float i) {
    if(i==2.0) return vec4(61.8,77.8,119.5,4.0);
    if(i==8.0) return vec4(0.0,93.0,174.0,4.0);
    if(i==13.0) return vec4(0.0,96.8,119.5,5.0);
    if(i==14.0) return vec4(0.0,0.0,119.5,4.0);
    if(i==17.0) return vec4(0.0,0.0,195.6,3.0);
    return vec4(0.0);
}
float sFoldWidth(float i) {
    if(i<0.5) return 103.0;
    if(i<1.5) return 87.2;
    if(i<2.5) return 86.6;
    if(i<3.5) return 89.8;
    return 78.3;
}
float sFoldHeight(float i) {
    if(i<0.5) return 86.9;
    if(i<1.5) return 70.6;
    if(i<2.5) return 70.6;
    if(i<3.5) return 70.6;
    return 70.6;
}
const vec4 SUBMENU=vec4(125.0,142.6,119.5,91.0);
float sMenuHeight(float i) {
    if(i==2.0) return 122.9;
    if(i==8.0) return 116.0;
    if(i==13.0) return 150.1;
    if(i==14.0) return 122.9;
    if(i==17.0) return 169.5;
    return 1.0;
}
float sMenuRow(float i,float j) {
    if(i==2.0) {
        if(j<0.5) return -43.8;
        if(j<1.5) return -16.7;
        if(j<2.5) return 10.5;
        return 43.8;
    }
    if(i==8.0) {
        if(j<0.5) return -40.5;
        if(j<1.5) return -13.5;
        if(j<2.5) return 13.5;
        return 40.5;
    }
    if(i==13.0) {
        if(j<0.5) return -57.4;
        if(j<1.5) return -30.2;
        if(j<2.5) return -3.1;
        if(j<3.5) return 24.1;
        return 57.4;
    }
    if(i==14.0) {
        if(j<0.5) return -44.7;
        if(j<1.5) return -17.8;
        if(j<2.5) return 9.2;
        return 42.2;
    }
    if(i==17.0) {
        if(j<0.5) return -0.6;
        if(j<1.5) return 30.6;
        return 61.9;
    }
    return 0.0;
}
