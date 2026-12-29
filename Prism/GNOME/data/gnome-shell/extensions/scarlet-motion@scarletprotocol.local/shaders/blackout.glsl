// SPDX-License-Identifier: GPL-3.0-or-later
// A two-stage power-down. A row of scan shutters closes in alternating
// directions. The last horizontal line discharges into three hot filaments.
uniform vec2 uSize;
uniform float uPhase, uLight;
float core(float d, float radius) {
    float q = d / max(.35,radius);
    return 1. / (1. + q*q);
}
// fragment
    vec4 base = cogl_color_out;
    vec2 uv = cogl_tex_coord_in[0].xy;
    vec2 p = (uv-.5)*uSize;
    float t = clamp(uPhase,0.,1.);
    float lane = floor(uv.y * 19.);
    float side = mod(lane,2.)*2.-1.;
    float cut = smoothstep(.035,.62,t);
    float reach = abs(p.y) - mix(.52*uSize.y,1.2,cut);
    float phase = (uv.x-.5)*side;
    float teeth = (.5 + .5 * sin(lane*16.07)) * 13. + 14.*phase;
    float lip = reach + teeth * sin(cut*3.1415926);
    float off = smoothstep(.57,.94,t);
    float width = mix(uSize.x*.52,1.,off);
    float d = max(lip,abs(p.x)-width);
    float mask = 1.-smoothstep(-.8,1.3,d);
    float flash = smoothstep(0.,.12,t)*(1.-smoothstep(.8,1.,t));
    float seam = core(d+1.,1.9);
    float glow = core(d,16.);
    float strips = .5+.5*cos(p.y*.84);
    float angle = p.x+.48*p.y;
    float spot = core(angle - clamp(floor(angle/12.+.5),-1.,1.)*12.,1.8)
        * core(p.y,10.) * smoothstep(.55,.76,t);
    float a = max(base.a*mask, flash*max(.86*seam,.48*glow));
    vec3 rgb = mix(base.rgb/max(.001,base.a),vec3(.12,.001,.026),(.29+strips*.24)*cut);
    rgb += uLight*flash*(vec3(1.,.005,.15)*(.9*glow+.72*seam)
           +vec3(1.,.75,.79)*(.8*core(d,.64)+spot));
    a=max(a,flash*spot);
    cogl_color_out=vec4(min(vec3(1.),rgb)*a,a)*(1.-smoothstep(.86,1.,t));
