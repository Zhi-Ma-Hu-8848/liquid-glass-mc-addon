// Original procedural voxel panoramas, 160 by 96 cells per slide.
// Adjacent panels move with the same continuous position as the drag surface.
float gHash(vec2 p) {
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
vec3 gScene(vec2 st,float n,float t) {
    vec2 cell=floor(st*vec2(160.0,96.0));
    float x=cell.x;
    float y=cell.y;
    bool sun=n==1.0;
    bool snow=n==2.0;
    bool pink=n==3.0;
    vec3 zenith=sun?vec3(.45,.23,.52):(snow?vec3(.04,.08,.28):(pink?vec3(.36,.60,.94):vec3(.095,.51,.74)));
    vec3 horizon=sun?vec3(1.0,.63,.26):(snow?vec3(.29,.69,.81):(pink?vec3(1.0,.81,.81):vec3(.98,.91,.69)));
    vec3 farHill=sun?vec3(.72,.29,.24):(snow?vec3(.22,.31,.55):(pink?vec3(.59,.47,.66):vec3(.19,.45,.48)));
    vec3 nearHill=sun?vec3(.28,.12,.21):(snow?vec3(.046,.12,.26):(pink?vec3(.27,.20,.36):vec3(.021,.206,.265)));
    vec2 star=vec2(pink?57.0:(snow?92.0:111.0),sun?34.0:(snow?21.0:25.0));
    float r=sun?13.0:8.0;
    vec2 d=cell-star;
    vec3 c=mix(zenith,horizon,sat(y/57.0));
    if(snow) {
        float k=x*.062+t*.41;
        float w=y-20.0-8.0*sin(k*.61)-4.0*cos(1.18*k);
        c+=vec3(.03,.55,.37)*exp(-.004*w*w)*(.65+.35*sin(x*.57+t));
        if(gHash(cell)>.986) c+=vec3(.77);
    }
    c+=horizon*.51*exp(-dot(d,d)/(r*r*4.0));
    if(max(abs(d.x),abs(d.y))<r) c=mix(LG_WHITE,horizon,.14);
    if(!snow && y<37.0) {
        vec2 cloudCell=floor(vec2((x+t*1.33)/16.0,y/3.0));
        float cloud=gHash(cloudCell+4.0*n);
        if(cloud>.84 || gHash(cloudCell+vec2(1.0,0.0)+4.0*n)>.91)
            c=mix(c,LG_WHITE,.23);
    }
    float h=49.0-12.0*cos(.07*x+2.0*n)-6.0*sin(.17*x)-gHash(vec2(floor(x/3.0),3.0))*4.0;
    if(y>=h) {
        c=mix(farHill,horizon,.2+.19*sat((y-h)*.095));
        if((snow||pink||n<.5) && y<38.0+sin(x*.5)*3.0) c=mix(c,LG_WHITE,snow?.85:.59);
    }
    float hx=floor(x/3.0);
    float ridge=55.0+7.0*cos(hx*.245+2.0*n)+8.0*sin(hx*.139)-4.0*gHash(vec2(hx,n));
    if(sun) ridge=60.0-24.0*step(.68,sin(floor(x/6.0)+1.7))*(.57+.43*cos(x*.04));
    if(y>=ridge) c=mix(farHill,nearHill,.40+.10*gHash(vec2(hx,3.0)));
    if(y>=65.0) {
        float w=gHash(vec2(floor(x/4.0)+floor(y*1.51),y));
        c=mix(horizon,farHill,.19+.53*(y-65.0)/30.0+.19*w);
        c=mix(c,nearHill,.13+.23*(y-65.0)/30.0);
        if(abs(d.x)<r*(.4+w) && w+.15*sin(t*3.0+y*.95)>.59) c=mix(c,LG_WHITE,.62);
    }
    float bank=72.0+sin(hx*.24+n)*2.0+12.0*cos(x*.043+2.56+n*.7)+gHash(vec2(hx,n))*3.0;
    if(y>=bank && (x<46.0 || x>130.0 || sun)) c=nearHill;
    if(!sun) {
        float a=floor(x/12.0);
        float v=gHash(vec2(a,n));
        float dx=abs(mod(x,12.0)-5.0);
        float dy=(74.0+6.0*cos(a*.43+n)-y);
        float tall=floor(16.0+21.0*v);
        if((a<3.0 || a>=11.0) && dy> -6.0) {
            if(dx<=1.0 && dy<tall-5.0) c=nearHill*.7;
            if(pink) {
                if(abs(dy-19.0)<7.0+v*5.0 && gHash(cell)>.08)
                    c=mix(vec3(.92,.37,.56),vec3(1.0,.84,.90),.3*gHash(cell)+.53*sat((dy-14.0)/13.0));
            } else if(dy>5.0 && dy<=tall && dx<=floor((tall-dy)*.19)+mod(floor(dy/2.0),3.0)-.4) {
                c=mix(nearHill*.65,farHill,.26*v);
                if(snow && mod(floor(dy/2.0),3.0)>1.0) c=mix(c,LG_WHITE,.63);
            }
        }
    }
    return c*(1.0-.43*smoothstep(63.0,93.0,y));
}

vec3 gCarousel(vec3 col,vec2 p) {
    if(p.x<0.0 || p.x>532.0 || p.y<116.0 || p.y>361.0) return col;
    float center=G_D.y;
    float i=floor((p.x-266.0)/372.0+center+.5);
    float gap=sat(abs(i-center));
    vec2 size=vec2(356.0,208.0)*(1.0-.126*gap);
    vec2 q=p-vec2(266.0+(i-center)*372.0,238.0);
    float edge=lgBox(q,size*.5,23.0);
    if(edge>3.0) return col;
    vec3 picture=gScene(q/size+.5,mod(i,4.0),G_T.w);
    picture=mix(picture,LG_DARK,gap*.38);
    picture=mix(picture,LG_WHITE,(.56-.28*gap)*stroke(edge+.85,1.15));
    return mix(col,picture,aaMask(edge)*smoothstep(-2.0,28.0,min(p.x,532.0-p.x)));
}
