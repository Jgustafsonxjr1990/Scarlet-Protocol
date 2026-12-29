// SPDX-License-Identifier: GPL-3.0-or-later
// A charge propagates along the actual panel rails, leaving labels and
// recording / sharing indicators legible. No idle frames are scheduled.
uniform vec2 uSize;
uniform float uOrigin, uLight, uPhase;
float peak(float x, float r) { float q = x / r; return 1. / (1. + q*q); }
// fragment
    vec2 p = cogl_tex_coord_in[0].xy * uSize;
    vec4 src = cogl_color_out;
    float d = min(p.y, uSize.y-p.y);
    float x = abs(p.x-uOrigin);
    float t = clamp(uPhase,0.,1.);
    float lengthPx = min(uSize.x*.36,540.);
    float q = x - lengthPx * t * (1.67-.67*t);
    float slots = 1.-smoothstep(.62,1.42,abs(mod(p.x+16.,32.)-16.));
    float gain = uLight * smoothstep(0.,.08,t) * (1.-smoothstep(.38,1.,t));
    float source = smoothstep(.05,.5,src.r-max(src.g,src.b*.52));
    float beam = peak(q,33.) + .48*peak(q+42.,12.) + .22*peak(q+80.,8.);
    float cap = peak(d-2.,2.8) * (1.-slots);
    float ring = peak(d-5.8,1.) * peak(q,44.);
    float falloff = (1.-smoothstep(5.,10.,d));
    vec3 hot = vec3(1.,.63,.63)*(beam*cap*(.29+source)+.5*ring);
    vec3 ruby = vec3(1.,.006,.13)*(beam*peak(d-3.,5.)*.64 + .36*peak(x,72.)*cap);
    cogl_color_out=vec4(min(vec3(src.a),src.rgb+(hot+ruby)*src.a*gain*falloff),src.a);
