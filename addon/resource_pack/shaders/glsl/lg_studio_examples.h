#include "lg_studio_counter.h"
float sBlurWord(vec2 p,vec4 word,float sigma) {
    if(sigma<.05) return sWord(p,word);
    vec2 mid=word.xy+word.zw*.5;
    vec2 reach=abs(p)-word.zw*.5;
    if(max(reach.x,reach.y)>=.0) return 0.0;
    float narrow=all(lessThan(abs(p)*3.0,word.zw))?texture2D(TEXTURE_2,(mid+p*1.5)/2048.0).g:0.0;
    if(sigma<1.0) return mix(sWord(p,word),narrow,smoothstep(.05,1.0,sigma));
    float wide=texture2D(TEXTURE_2,(mid+p)/2048.0).b;
    return mix(narrow,wide,sat((sigma-1.0)/2.6))*min(1.0,3.6/sigma);
}
float sSpell(vec2 p,vec4 word,float count,float age) {
    float column=floor(sat(p.x*3.0/word.z+.5)*count);
    float t=1.0-pow(1.0-sat((age-.01*column)/.25),3.35);
    return t*sBlurWord(p,word,(1.0-t)*6.8);
}
vec3 sActionInk(vec3 c,vec2 q) {
    bool wave=SP==4.0;
    bool idle=SD.y<.5;
    bool loaded=SD.y>1.5;
    vec4 b=sAction();
    vec2 p=q-b.xy;
    float age=SD.w;
    float height=wave?32.6:36.4;
    float scale=1.0+.08*SA+.04*SW*(1.0-sat(SA));
    float halfBody=.5*sActionPull(b);
    float dropX=(b.z-b.w)*.5;
    vec2 arrow=(p-vec2(dropX,0.0))/scale;
    if(idle) {
        float icon=sArrow((wave?vec2(-arrow.y,arrow.x):arrow)*(wave?1.4:1.04),1.21);
        vec2 body=(p+vec2(halfBody,0.0))/scale;
        vec4 word=wave?S_PAY:S_DEPLOY;
        float label=sSpell(body,word,wave?7.0:20.0,age);
        c=mix(c,LG_WHITE,sat(label+icon));
    } else {
        float dx=loaded?(wave?18.4:29.5):(wave?23.5:34.0);
        float drift=1.0-pow(1.0-sat(age/.3),4.0);
        vec2 stat=(p-vec2(mix(dropX,dx*scale,drift),0.0))/scale;
        vec2 a=p/scale*vec2(wave?.94:.995,wave?.95:1.0)+vec2(wave?6.0:9.1,0.0);
        vec4 word=loaded?(wave?S_PAID:S_DEPLOYED):(wave?S_PAYING:S_DEPLOYING);
        float label=sSpell(a,word,wave?(loaded?4.0:6.0):(loaded?8.0:9.0),age-(wave && loaded?.0:.018));
        float angle=mod(atan(stat.y,stat.x+.0001)-ST*6.7,PI2)/PI2;
        
        float tick=sTrace(stat,vec2(-4.1,-.4),vec2(-.9,2.95),vec2(4.5,-3.0),1.39,smoothstep(.135,.54,age));
        float spin=sStroke(length(stat)-(wave?4.2:4.9),1.27)*smoothstep(.0,.21,angle);
        float mark=loaded?tick:spin*smoothstep(0.0,.125,age);
        c=mix(c,wave && loaded?vec3(.045):LG_WHITE,sat(label+mark));
    }
    if(wave) {
        float turnover=loaded?smoothstep(.295,.425,age):0.0;
        float top=sWord((q+vec2(.0,46.0))*vec2(1.072,1.0),S_AMOUNT);
        float head=sWord(q+vec2(.0,46.0),S_SUCCESS);
        c=mix(c,TYPE,mix(top,head,turnover));
        vec2 foot=(q-vec2(0.0,40.0))*1.065;
        float note=mix(sWord(foot,S_TICKETS),sWord(foot,S_ORDER),turnover);
        if(loaded && SH==2.0) note+=sLine(foot,vec2(-42.0,6.4),vec2(42.0,6.4),.6);
        c=mix(c,SH==2.0?TYPE:GREY,sat(note));
    } else {
        float start=sWord(q-vec2(7.5,27.0),S_START);
        start+=sRestore(q-vec2(-26.4,27.0));
        c=mix(c,SH==2.0?TYPE:GREY,sat(start));
    }
    return c;
}
vec3 sAlarm(vec3 c,vec2 q) {
    c=mix(c,GREY,sAlarmIcon((q-vec2(-237.0,-29.0))*.794));
    c=mix(c,GREY,sLeft((q-vec2(-226.0,-29.0))*vec2(1.02,1.0),S_TIME));
    c=mix(c,GREY,sLeft(q-vec2(-174.5,-29.0),S_WAKE));
    c=mix(c,TYPE,sLeft((q-vec2(-247.0,12.0))*vec2(1.037,1.0),S_CLOCK));
    c=mix(c,LG_WHITE,sWord((q-vec2(135.0,-41.0))*(1.0+.05*sDown(1.0)),S_SNOOZE));
    float finish=sat(sUnit(EXTRA_VECTOR2.z).y);
    vec2 t=(q-sThumb())/sUnit(SD.w);
    float shrink=1.0-.75*finish;
    float square=lgBox(t,vec2(10.6)*shrink,4.5*shrink);
    float blur=4.0*finish;
    float mask=blur<.1?sMask(square):1.0-smoothstep(-blur,blur,square);
    c=mix(c,TYPE,mask*(1.0-finish));
    float scale=.25+.75*finish;
    vec2 a=vec2(-7.2,-1.0)*scale,b=vec2(-1.7,5.8)*scale,d=vec2(7.1,-7.1)*scale;
    float line=min(lgLine(t,a,b),lgLine(t,b,d));
    blur=4.0*(1.0-finish);
    float mark=blur<.1?sStroke(line,2.07):1.0-smoothstep(-blur,blur,line-1.035*scale);
    return mix(c,LG_WHITE,mark*finish);
}
vec3 sSelection(vec3 c,vec2 q) {
    if(SP==5.0) {
        c=mix(c,TYPE,sLeft(q-vec2(-15.0,-6.9),S_NOTIFICATION));
        c=mix(c,vec3(.47),sLeft(q-vec2(-15.0,7.4),S_BANNERS));
    } else if(SP==6.0) {
        c=mix(c,TYPE,sLeft(q-vec2(-40.0,-14.5),S_REMEMBER));
        c=mix(c,TYPE,sLeft(q-vec2(-40.0,14.5),S_CIRCLE));
    } else {
        c=mix(c,TYPE,sLeft(q-vec2(-145.0,-16.0),S_BRIGHTNESS));
        c=mix(c,GREY,sRolling(q+vec2(0.0,16.0),false));
        c=mix(c,GREY,sMoon(q-vec2(-140.0,10.0))+sSun(q-vec2(140.0,10.0)));
    }
    return c;
}
vec3 sInput(vec3 c,vec2 q) {
    vec2 p=q-vec2(SD.x,0.0);
    c=mix(c,TYPE,sLeft(p-vec2(-143.5,-28.8),S_EMAIL));
    c=mix(c,GREY,sMail(p-vec2(-134.0,0.0)));
    if(!SHAS) c=mix(c,vec3(.52),sLeft(p-vec2(-122.0,0.0),S_EXAMPLE));
    c=mix(c,LG_WHITE,sWord((q-vec2(111.3,0.0))/sSwell(2.0),SD.y==1.0?S_SUBSCRIBED:S_SUBSCRIBE));
    if(SD.y>=2.0 && SD.w<1.0) {
        float rise=SD.z;
        float visibility=sat(rise)*(1.0-SD.w);
        float blur=2.72*(1.0-sat(rise))+8.16*SD.w;
        float scale=.9+.1*rise+.4*SD.w;
        vec2 z=(p-vec2(-43.5,35.8+13.6*(1.0-rise-SD.w)))/scale;
        vec4 label=SD.y==2.0?S_MISSING:S_MISMATCH;
        float d=sPill(z,vec4(0.0,0.0,label.z*.355+18.0,21.8));
        float mask=1.0-smoothstep(-.55-blur,.55+blur,d);
        c=mix(c,vec3(.87,.791,.803),mask*visibility);
        c=mix(c,vec3(.646,.142,.168),visibility*sBlurWord(z/1.065,label,blur));
    }
    return c;
}
float sSchedule(vec2 q,float label) {
    if(label<.5) return 0.0;
    vec4 day=stWeekday(mod(floor(label/512.0),8.0));
    vec4 month=stMonthname(mod(label,16.0)-1.0);
    float date=mod(floor(label/16.0),32.0);
    float h=mod(floor(label/4096.0),16.0);
    float minutes=mod(floor(label/65536.0),16.0)*5.0;
    float hourW=h<10.0?6.0:12.0;
    float dateW=date<10.0?6.0:12.0;
    float span=day.z/3.0+month.z/3.0+dateW+hourW+49.0;
    vec2 p=q-vec2(-.5*span,106.0);
    float result=sLeft(p,day);
    p.x-=day.z/3.0+1.0;
    result+=sLeft(p,month);
    p.x-=month.z/3.0+1.6+dateW*.5;
    result+=sNumber(p*1.16,date,dateW/6.0,6.95,true);
    p.x-=dateW*.5+2.0;
    result+=sLeft(p,S_AT);
    p.x-=S_AT.z/3.0+1.5+hourW*.5;
    result+=sNumber(p*1.16,h,hourW/6.0,6.95,true);
    p.x-=hourW*.5+1.0;
    result+=sWord(p,S_COLON);
    p.x-=7.6;
    result+=sNumber(p*1.16,minutes,2.0,6.95,true);
    p.x-=8.0;
    return sat(result+sLeft(p*1.27,stPeriod(floor(label/1048576.0))));
}
vec3 sDrum(vec3 c,vec2 q) {
    if(q.y>94.0) return mix(c,vec3(.43),sSchedule(q,EXTRA_VECTOR2.w));
    if(q.y>52.0) {
        float k=q.x< -54.0?0.0:(q.x<39.0?1.0:2.0);
        vec2 pt=(q-sQuick(k).xy)/sSwell(k+2.0);
        return mix(c,k==1.0?TYPE:LG_WHITE,sWord(pt,k==0.0?S_HOUR:(k==1.0?S_TOMORROW:S_MONDAY)));
    }
    if(abs(q.x)>93.0 || q.y< -112.0) return c;
    float col=q.x< -59.0?.0:(q.x< -31.0?1.0:(q.x<8.0?2.0:(q.x<36.0?3.0:(q.x<63.0?4.0:5.0))));
    float cx=col==.0?-74.0:(col==1.0?-44.0:(col==2.0?-11.0:(col==3.0?23.0:(col==4.0?49.0:77.0))));
    float limit=28.0+floor(SD.x/131072.0);
    float start=col==.0?mod(SD.x,16.0):(col==1.0?mod(floor(SD.x/16.0),32.0):
                (col==2.0?1970.0+mod(floor(SD.x/512.0),256.0):
                (col==3.0?mod(SD.y,16.0):(col==4.0?mod(floor(SD.y/16.0),16.0):mod(floor(SD.y/256.0),2.0)))));
    float code=mod(floor((col<3.0?SD.z:SD.w)/pow(256.0,mod(col,3.0))),256.0)-128.0;
    float offset=sign(code)*(abs(code)<=96.0?abs(code)/96.0:1.0+(abs(code)-96.0)/15.0);
    // Project each row onto a rotating cylinder. The inverse projection
    // determines which row covers this pixel and how tall it appears here.
    float y=q.y+30.5;
    float angle=asin(clamp(y/82.2528,-1.0,1.0));
    float row=floor(angle/.34906585+offset+.5);
    float theta=.34906585*(row-offset);
    float z=cos(theta);
    if(z<.06) return c;
    float v=start+row;
    if(col==2.0 && (v<1970.0 || v>2099.0)) return c;
    if(col==5.0 && (v<.0 || v>1.0)) return c;
    float perspective=4.0/(5.0-z);
    vec2 p=vec2(q.x-cx,(y-82.2528*sin(theta))/z)/perspective;
    float glyph;
    if(col==.0) glyph=sWord(p,stMonth(mod(v-1.0,12.0)));
    else if(col==5.0) glyph=sWord(p,stPeriod(v));
    else if(col==2.0) glyph=sNumber(p*.924,v,4.0,6.89,true);
    else {
        v=col==1.0?mod(v-1.0,limit)+1.0:(col==3.0?mod(v-1.0,12.0)+1.0:mod(v,12.0)*5.0);
        bool small=v<10.0 && col!=4.0;
        glyph=sNumber(p*.93,v,small?1.0:2.0,6.8,true);
    }
    float appear=sat((ST-.07*col)/.36);
    float intensity=abs(y)<12.24?1.0:.5*pow(max(.0,z),1.5);
    return mix(c,TYPE,glyph*intensity*(1.0-pow(1.0-appear,5.0)));
}
vec3 sWeather(vec3 c,vec2 q) {
    if(q.x< -26.0) {
        c=mix(c,TYPE,sLeft(q-vec2(-143.0,-41.0),S_CITY));
        vec2 p=q-vec2(-99.0,-41.0);
        float mark=max(abs(p.x+p.y)*.62-1.55,abs(p.x+p.y*.1)-2.8);
        c=mix(c,TYPE,sMask(max(mark,max(p.y-2.55,-p.y-2.55))));
        c=mix(c,TYPE,sLeft((q-vec2(-143.0,-18.5))*vec2(1.068,1.0),S_TEMP));
        c=mix(c,TYPE,sCloud(q-vec2(-136.0,17.4)));
        c=mix(c,TYPE,sLeft(q-vec2(-143.0,31.7),S_CLOUDY));
        c=mix(c,GREY,sLeft(q-vec2(-143.0,42.6),S_HIGH));
    } else {
        c=mix(c,TYPE,sLeft(q-vec2(-7.5,-29.0),S_SATURDAY));
        c=mix(c,TYPE,sRight(q-vec2(141.5,-34.0),S_DATE));
        for(int i=0;i<2;i++) {
            vec2 p=q-vec2(-4.0,8.0+27.0*float(i));
            c=mix(c,i==0?BLUE:vec3(1.0,.39,.2),sMask(lgBox(p,vec2(1.28,10.8),1.28)));
            c=mix(c,TYPE,sLeft(p-vec2(5.9,-6.4),i==0?S_REVIEW:S_STANDUP));
            c=mix(c,GREY,sLeft(p-vec2(5.9,4.9),i==0?S_STUDIOEVENT:S_ROOM));
        }
    }
    return c;
}
vec3 sBadge(vec3 c,vec2 q) {
    c=mix(c,TYPE,sLeft(q-vec2(-104.5,-21.5),S_MONTH));
    c=mix(c,GREY,sLeft(q-vec2(-104.5,6.0),S_BADGE1));
    c=mix(c,GREY,sLeft(q-vec2(-104.5,23.6),S_BADGE2));
    return c;
}
