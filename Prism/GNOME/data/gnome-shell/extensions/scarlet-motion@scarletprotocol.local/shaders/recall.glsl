// SPDX-License-Identifier: GPL-3.0-or-later
// Three rigid optical vanes. First separate the panes, then close the
// louvers and light their cores. The whole cluster travels as one piece.
uniform vec2 uSize;
uniform float uFold, uLight, uLeft, uTop, uWidth, uHeight, uAxisX, uAxisY;
float optics(float d, float width) {
    float a = d / max(.5, width);
    return 1. / (1. + a*a);
}
// fragment
    vec2 size = max(vec2(1.), vec2(uWidth, uHeight) * uSize);
    vec2 xy = (cogl_tex_coord_in[0].xy - vec2(uLeft,uTop)) * uSize;
    float t = clamp(uFold,0.,1.);
    float dx = min(.29 * size.y, .21 * size.x);
    float span = (size.x + dx) / 3.;
    float q = xy.x + dx * (xy.y / size.y - .5) + .5 * dx;
    float lane = clamp(floor(q / span), 0., 2.);
    float direction = uAxisX + uAxisY * .2;
    float index = mix(lane, 2.-lane, step(0., direction));
    float f = smoothstep(.018+.068*index,.56+.063*index,t);
    float halfWidth = mix(span*.501, min(.058*size.x, .088*size.y), f);
    float y = xy.y - size.y * (.5 - .038 * (lane-1.) * f);
    float x = q - (lane+.5)*span;
    float gap = max(abs(x)-halfWidth, abs(y)-size.y*mix(.51,.342,f));
    float inside = 1.-smoothstep(-1.,1.,gap);
    float light = smoothstep(.015,.25,t);
    float fin = .5+.5*cos(y*.44+.4*lane);
    float lip = optics(gap+2.5,2.);
    float etched = optics(gap+9.,1.);
    float halo = optics(gap,17.);
    float prism = smoothstep(.11,.83,f);
    float sweep = optics(y-size.y*(.66-1.35*f), size.y*.09);
    vec4 base = cogl_color_out;
    vec3 ruby = vec3(1.,.006,.126);
    vec3 glass = mix(vec3(.40,.001,.046),ruby,.29+.46*fin+.23*sweep);
    glass += vec3(1.,.42,.49)*(.32*sweep+.63*optics(x+halfWidth*.46,2.));
    vec3 c = mix(base.rgb/max(.001,base.a),glass,prism);
    c = mix(c,ruby,clamp((.78*lip+.38*halo+.50*etched)*light*uLight,0.,1.));
    c += vec3(1.,.69,.73)*uLight*light*(.84*optics(gap+1.4,.85)+.59*sweep*lip+.35*etched*sweep);
    float coverage = mix(base.a,1.,prism);
    float a = inside * coverage;
    float bloom = (1.-inside)*halo*.42*light*uLight*coverage;
    float fade = 1.-smoothstep(.91,1.,t);
    cogl_color_out = vec4(min(c,vec3(1.))*a+ruby*bloom, min(1.,a+bloom))*fade;
