#version 440
// SPDX-License-Identifier: GPL-2.0-or-later
// Black Glass. Work in source coordinates so the wet surface, lenses and
// reflected light remain registered with one another at every crop and DPI.
layout(location=0) in vec2 qt_TexCoord0;
layout(location=0) out vec4 fragColor;
layout(std140,binding=0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float seconds;
    float power;
    float lenses;
    float wet;
    float reflection;
};
layout(binding=1) uniform sampler2D plate;
const vec2 sizePx=vec2(1586.,992.);
const float pi2=6.28318531;
float sq(float a) { return a*a; }
float bell(float a) { return exp2(-a*a); }
float rnd(float seed) {
    vec3 v=fract(vec3(seed,seed+5.39,seed+3.09)*vec3(.1359,.1145,.1274));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
vec3 light(vec3 raw, vec2 p) {
    // Centre lines of the three precisely raked LED diffusers. Do not draw
    // an overlay over black pixels between them or wash out the ribbing.
    float col=p.x+.553*p.y;
    float lamp=clamp(floor((col-1145.)/185.),0.,2.);
    float center=1236.+lamp*184.;
    float film=bell((col-center)/53.)*smoothstep(175.,253.,p.y)*(1.-smoothstep(695.-25.*lamp,820.-24.*lamp,p.y));
    float warm=max(0.,raw.r-max(raw.g,raw.b));
    float red=smoothstep(.016,.58,warm);
    float cycle=seconds*pi2/6.;
    float charge=.5+.5*cos(cycle-.88*lamp);
    float roll=fract(seconds/4.-.068*lamp)-.5;
    float lobe=bell((p.y-501.+roll*1230.+28.*lamp)/131.);
    float flare=(.15+.85*charge)*film;
    vec3 c=raw;
    c*=1.+lenses*power*red*(-.35+.29*charge+.29*lobe);
    c+=lenses*power*vec3(1.,.085,.135)*(.093*flare+.17*lobe*film)*smoothstep(.028,.39,raw.r);
    c.gb+=power*lenses*red*vec2(.18,.146)*(flare*.26+film*lobe);
    // A broad suspended softbox and a narrower, reflected scarlet strip.
    // Both modulate the plate's actual brightness and surface roughness.
    float x=p.x+.245*(p.y-350.);
    float u=.5+.5*sin(cycle*.5-.8);
    float beamX=80.+1420.*u;
    float pass=bell((x-beamX)/184.);
    float curve=p.y-.000042*sq(p.x-515.)+.232*p.x;
    float edge=bell((curve-430.)/30.);
    float shoulder=smoothstep(0.,.29,raw.g)*(1.-red);
    float gloss=.58*pass+.25*bell((x-beamX+158.)/38.);
    c+=reflection*power*vec3(1.,.93,.99)*shoulder*(gloss-.18)*.54;
    float trace=bell((p.x-1660.+1900.*fract(seconds/8.))/165.);
    c+=reflection*power*vec3(1.,.026,.096)*(.28*trace+.064*pass)*max(edge*min(1.,raw.r*7.),warm*.74);
    // Weak reflected spill reads in the black glass without obscuring icons.
    c+=reflection*power*vec3(.036,.012,.018)*pass*min(1.,sqrt(raw.r*4.))*bell((p.y-376.)/265.);
    return c;
}
void main() {
    vec2 uv=qt_TexCoord0;
    vec2 p=uv*sizePx;
    vec3 raw=texture(plate,uv).rgb;
    vec3 c=light(raw,p);
    // Surface tension holds each bead until it is heavy enough. It accelerates,
    // slides down the glass, and leaves a tapering, short-lived specular trail.
    if(wet>.1) {
        float lane=floor(p.x/116.);
        float seed=rnd(lane+28.);
        float tempo=2.+floor(2.*rnd(lane+4.));
        float phase=fract(seconds*tempo/24.+seed);
        float y=clamp((phase-.16)*1.34,0.,1.);
        float head=mix(40.+200.*seed,1066.,y*(y*.70+.30));
        float radius=3.65+4.8*rnd(lane+9.);
        float strength=wet*smoothstep(.0,.15,phase)*(1.-smoothstep(.86,.98,phase));
        float pathX=(lane+.21+.58*rnd(lane+11.))*116.+sin(p.y*.023+lane)*1.68+cos(p.y*.008+seed)*6.2;
        vec2 dp=vec2(p.x-pathX,(p.y-head)/(.96+y*.66))/radius;
        float d=length(dp);
        float activeGlass=smoothstep(48.,245.,p.y+p.x*.1)*(1.-smoothstep(854.,985.,p.y));
        strength*=activeGlass;
        if(d<1.09 && strength>.001) {
            vec2 n=dp*vec2(.86,.81);
            vec2 refracted=uv-n*vec2(.019,.030);
            vec3 inside=texture(plate,refracted).rgb;
            float edge=smoothstep(.72,1.04,d);
            float spec=bell(length(dp-vec2(-.34,.56))/.185);
            float arc=bell((d-.79)/.15)*max(0.,dot(n,vec2(-.90,.64)));
            float inv=bell(length(dp-vec2(.41,-.54))/.24);
            vec3 bead=inside*mix(.87,.18,edge)+vec3(.98,.12,.16)*(arc*.74+inv*.44);
            bead+=vec3(1.,.91,.94)*spec*.81;
            c=mix(c,bead,strength*(1.-smoothstep(.87,1.06,d)));
        } else if(dp.y<0. && dp.y>-18.) {
            float trail=bell(dp.x/.24)*smoothstep(-18.,-.4,dp.y)*strength;
            c=mix(c,c*.81+vec3(.078,.019,.03),trail);
        }
    }
    fragColor=vec4(clamp(c,vec3(0.),vec3(1.)),1.)*qt_Opacity;
}
