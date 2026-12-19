vec4 gThemeWord(float n) {return n<.5?W_THEME0:(n<1.5?W_THEME1:(n<2.5?W_THEME2:W_THEME3));}
vec4 gStyleWord(float n) {return n<.5?W_STYLE0:(n<1.5?W_STYLE1:W_STYLE2);}
vec4 gName(float branch,float n) {
    if(branch==0.0) return n<.5?W_BASIC:(n<1.5?W_FIELDS:(n<2.5?W_MENUS:W_MOTION));
    if(branch==1.0) return gStyleWord(n);
    if(branch==2.0) return n<.5?W_KIND0:(n<1.5?W_KIND1:W_KIND2);
    return n<.5?W_DIRECTION0:(n<1.5?W_DIRECTION1:W_DIRECTION2);
}
float gLabel(vec2 p,vec4 b,float branch) {
    float n=branch==0.0?4.0:3.0;
    float i=gChoice(p,b,n);
    return word(p-gCenter(b,n,i),gName(branch,i));
}
