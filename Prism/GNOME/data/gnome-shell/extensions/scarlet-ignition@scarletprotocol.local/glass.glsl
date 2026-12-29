// SPDX-License-Identifier: GPL-2.0-or-later
// Prism 10.8. Louver centers measured in the 1585 by 992 plate. Preserve premultiplied alpha.
uniform float seconds;
uniform float power;
uniform float startup;
uniform float rain;
const vec2 sz=vec2(1585.,992.);
const float tau=6.283185307;
const vec3 ruby=vec3(1.,.018,.145);
float g(float x) { return exp2(-x*x); }
float rand1(float i) {
    vec3 p=fract(vec3(i+2.01,i+9.8,i)*vec3(.1321,.1937,.1793));
    p+=dot(p,p.zyx+27.57);
    return fract((p.x+p.z)*p.y);
}
vec3 metal(vec3 src, vec2 p) {
    float x=p.x, y=p.y;
    float red=max(0.,src.r-max(src.g,src.b));
    float emit=smoothstep(.025,.57,red);
    float cool=(1.-emit)*smoothstep(.006,.31,src.g);
    float u=x+.576*y;
    float k=clamp(floor((u-1176.)/177.),0.,2.);
    float axis=1264.+177.*k;
    float side=(u-axis)/(46.+2.*k);
    float top=246.-20.*k;
    float base=815.-36.*k;
    float h=(base-y-.09*(u-axis))/(base-top);
    float cut=smoothstep(-.025,.028,h)*(1.-smoothstep(.966,1.028,h));
    float aperture=cut*(1.-smoothstep(.72,1.30,abs(side)));
    float lamp=aperture*emit;
    // Stagger the motion between the optical ribs, preserving the dark gaps.
    float ribs=47.-2.*k;
    float tooth=h*ribs+.32*side;
    float prism=(floor(tooth)+.5)/ribs;
    float facet=1.-smoothstep(.04,.46,abs(fract(tooth)-.34));
    float on=smoothstep(-.20,.19,startup*2.08-.32*k-prism);
    float cycle=seconds*tau/6.;
    float bias=.5+.5*cos(cycle-.90*k-1.4*h);
    // One bright leading edge and a slower secondary reflection. Time wraps
    // while both edges are physically outside the diffuser.
    float t=fract((seconds-.265*k)/6.);
    float rise=clamp(t*2.41,0.,1.);
    float front=-.46+rise*(2.35-.43*rise);
    float d=prism-front;
    float crest=g(d/.067)+.18*g((d+.148)/.036);
    float wake=g((d+.15)/.265);
    float trail=g((h-1.94+3.74*t)/.21);
    float glow=g(side/1.92)*cut;
    float lift=.40*bias+.58*wake+.24*trail;
    float reflection=g((h-.5-.67*cos(cycle*.5-.32*k)-side*.15)/.125);
    float gasket=g((abs(side)-1.045)/.069)*cut;
    float relief=1.-.13*abs(side);
    vec3 color=src;
    // Reference dark current is visible even at the start of the sequence.
    color*=1.-.59*emit*(1.-on)*glow;
    color*=1.+lamp*on*(-.44+lift*power*relief);
    color+=power*lamp*on*vec3(.20,.13,.105)*facet*(reflection+.57*crest);
    color+=power*gasket*on*vec3(.58,.235,.29)*(reflection+.24*lift);
    color+=power*lamp*on*vec3(.15,.16,.14)*g(side/.55)*g((d+.08)/.07)*facet;
    color+=power*on*lamp*vec3(.31,.47,.53)*crest*(.58+.42*src.r);
    color+=power*on*lamp*vec3(.042,.0,.113)*(.64+.66*bias);
    color+=power*on*ruby*glow*(.055*lift+.142*g(d/.126))*(.25+.75*src.r);
    // Light passing over the curved brushed shoulder. Use the actual neutral
    // reflection in the texture as the material response, preserving the grain.
    float sweep=.5-.5*cos(seconds*tau/12.+.26);
    float b=x+.31*y-(90.+1850.*sweep);
    float sky=.76*g(b/214.)+.26*g((b-176.)/33.);
    color+=power*cool*(sky-.245)*vec3(.62,.60,.66);
    float channel=y-.000045*(x-650.)*(x-650.)+.271*x-425.;
    float rail=g(channel/20.);
    float pass=g((x-1980.+2400.*fract(seconds/6.+.22))/152.);
    float edge=max(rail*smoothstep(.011,.24,src.r),red*(1.-aperture));
    color+=power*edge*vec3(1.,.115,.32)*(.54*pass+.16*sky);
    color+=power*vec3(.123,.008,.026)*g(channel/69.)*pass*sky;
    // A caustic tracks the underside of the housing, distinct from the lens.
    float q=(x-1090.)*.003;
    float sill=y-862.+(x-1090.)*.32+q*q*40.;
    color+=power*vec3(.71,.10,.19)*cool*g(sill/92.)*(.10+.72*pass);
    return color;
}
// fragment
    vec2 uv=cogl_tex_coord_in[0].xy;
    vec2 p=uv*sz;
    vec3 c=metal(cogl_color_out.rgb,p);
    // Condensate pins briefly, gathers mass and accelerates down the cover.
    // Local normals and a thin specular meniscus keep the red and white
    // reflections on opposite sides of the bead. No camera motion.
    if (rain > .5) {
        float lane=floor(p.x/103.);
        float seed=rand1(lane+19.);
        float tempo=1.+floor(3.*rand1(lane+5.));
        float phase=fract(seconds*tempo/24.+seed);
        float v=smoothstep(.105,.37,phase);
        float fall=clamp((phase-.22)*1.33,0.,1.);
        float head=mix(24.+207.*seed,1048.,.77*fall*fall+.23*fall);
        float radius=(2.1+4.6*rand1(lane+75.))*(.68+.32*v);
        float alpha=smoothstep(0.,.17,phase)*(1.-smoothstep(.91,1.,phase));
        float path=103.*(lane+.18+.64*rand1(lane+37.))+sin(p.y*.014+lane)*4.1+cos(p.y*.037+seed)*1.16;
        vec2 dp=vec2(p.x-path,(p.y-head)/(.87+.83*fall))/radius;
        float r2=dot(dp,dp);
        if(r2<1.19 && alpha>.001) {
            vec2 n=dp*vec2(.88,.85);
            vec3 sampleC=texture2D(cogl_sampler0,uv-n*vec2(.014,.022)).rgb;
            float dist=sqrt(r2);
            float spec=g(length(dp-vec2(-.32,.59))/.195);
            float arc=g((dist-.79)/.14)*max(0.,dot(n,vec2(.84,-.67)));
            float back=g(length(dp-vec2(.32,-.48))/.285);
            vec3 bead=sampleC*mix(.85,.15,smoothstep(.64,1.,dist));
            bead+=vec3(1.,.09,.26)*(.7*arc+.32*back)+vec3(.91,.88,.94)*spec*.72;
            c=mix(c,bead,alpha*(1.-smoothstep(.84,1.08,dist)));
        } else if(dp.y<0. && dp.y>-19.) {
            float tail=g(dp.x/.20)*smoothstep(-19.,-.3,dp.y)*alpha*v;
            c=mix(c,c*.83+vec3(.063,.009,.022),tail);
        }
    }
    cogl_color_out=vec4(clamp(c,vec3(0.),vec3(1.))*cogl_color_out.a,cogl_color_out.a);
