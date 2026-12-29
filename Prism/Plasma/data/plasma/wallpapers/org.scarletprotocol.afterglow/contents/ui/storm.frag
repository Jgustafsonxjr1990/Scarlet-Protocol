#version 440
// SPDX-License-Identifier: GPL-2.0-or-later
layout(location=0) in vec2 qt_TexCoord0;
layout(location=0) out vec4 fragColor;
layout(std140,binding=0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float elapsed;
    float closeView;
};
// Smooth evolving density field in wind shear. This shader draws only emitted sky light.
float sampleCell(vec2 p) {
    vec3 u=fract(p.xyx*vec3(.1031,.1030,.0973));
    u+=dot(u,u.yzx+33.33);
    return fract((u.x+u.y)*u.z);
}
float smoothNoise(vec2 p) {
    vec2 uv=fract(p), i=floor(p);
    uv=uv*uv*(3.0-2.0*uv);
    float a=mix(sampleCell(i),sampleCell(i+vec2(1,0)),uv.x);
    float b=mix(sampleCell(i+vec2(0,1)),sampleCell(i+vec2(1,1)),uv.x);
    return mix(a,b,uv.y);
}
float turbulence(vec2 p, float t) {
    float result=0., weight=.51;
    for(int i=0;i<5;i++) {
        result+=weight*smoothNoise(p+vec2(t,float(i)*.032*t));
        weight*=.506;
        p=mat2(1.72,1.06,-1.06,1.72)*p+vec2(6.8,-.47*t);
    }
    return result;
}
float building(float x,float start,float end,float low) {
    return (smoothstep(start-.015,start,x)-smoothstep(end,end+.015,x))*low;
}
void main() {
    vec2 uv=qt_TexCoord0;
    float t=elapsed*.098;
    vec2 p=uv*vec2(4.65,3.6);
    p.y-=.62*p.x;
    float large=turbulence(p+vec2(15.1,2.6),t*.58);
    float middle=turbulence(p*1.86+vec2(large*1.4,large*2.35),t);
    float ridge=1.-abs(2.*middle-1.0);
    float small=turbulence(3.8*p+vec2(1.3*middle,2.9*middle)-vec2(.12*t,.06*t),t*1.47);
    float mass=large*.52+middle*.29+small*.19;
    float horizon=.96-building(uv.x,.09,.13,.081)-building(uv.x,.39,.427,.106);
    horizon-=building(uv.x,.631,.678,.29)+building(uv.x,.679,.72,.12);
    horizon-=building(uv.x,.725,.807,.48)+building(uv.x,.892,.925,.24);
    float visible=1.-smoothstep(horizon-.165,horizon,uv.y);
    if(closeView>.5) {
        visible*=smoothstep(.261,.319,uv.x)*(1.-smoothstep(.58,.687,uv.x));
        visible*=1.-smoothstep(.16,.74,uv.y);
        visible*=1.-building(uv.x,.314,.353,.92)*smoothstep(.035,.20,uv.y);
    }
    float molten=smoothstep(.38,.73,mass+.09*uv.y);
    float edge=smoothstep(.38,.62,small*.55+middle*.45)*ridge;
    vec3 deep=vec3(.065,.013,.038);
    vec3 ember=vec3(.68,.009,.029);
    vec3 light=vec3(1.,.123,.07);
    vec3 color=mix(deep,ember,molten*.95);
    color=mix(color,light,clamp(edge*molten*molten*.49,0.,.65));
    float alpha=qt_Opacity*visible*(.45+.38*molten);
    fragColor=vec4(color*alpha,alpha);
}
