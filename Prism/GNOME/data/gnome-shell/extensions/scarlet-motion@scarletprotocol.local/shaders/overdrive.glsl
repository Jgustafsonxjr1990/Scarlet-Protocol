uniform vec2 uSize;
// SPDX-License-Identifier: MIT

uniform float uTravel;

uniform float uLight;
uniform float uLeft;
uniform float uTop;
uniform float uWidth;
uniform float uHeight;

// Two inverse-square lobes give a tight emitter and a longer falloff.
// Avoid a texture blur or a second framebuffer pass for the halo.
float lobe(float d) {
    float v = 1.0 / (1.0 + d*d);
    return v*v;
}

float edgeDistance(vec2 p, vec2 size) {
    vec2 gap = min(p, size - p);
    return min(gap.x, gap.y);
}

// Darken the smoked substrate first. Optical highlights then roll toward
// warm white only at the hottest part of the narrow scarlet reflection.
vec3 enamel(vec3 base, float shade, float ruby, float glint, float energy) {
    vec3 glass = base * (1.0 - min(.52, shade * energy));
    vec3 red = vec3(1.0, .010, .28);
    vec3 flash = vec3(1.0, .86, .84);
    vec3 lit = mix(glass, red, clamp(ruby * energy, 0.0, .96));
    return mix(lit, flash, clamp(glint * energy, 0.0, .83));
}

// fragment
    vec2 canvas = max(vec2(1.0), uSize);
    vec2 size = max(vec2(1.0), canvas * vec2(uWidth, uHeight));
    vec2 p = (cogl_tex_coord_in[0].xy - vec2(uLeft, uTop)) * canvas;
    vec2 uv = p / size;
    vec4 src = cogl_color_out;
    float edge = edgeDistance(p, size);
    float alpha = src.a;
    vec3 base = src.rgb / max(.0001, alpha);
    float frame = smoothstep(-1.5, .5, edge);
    // Keep glass and shell shadows premultiplied, including at zero opacity.
    // The captured frame sweeps into the resized one. A diagonal reflection
    // catches the upper rail first, then runs down the two side bevels.
    float t = clamp(uTravel, 0.0, 1.0);
    float pulse = smoothstep(.0, .20, t) * (1.0 - smoothstep(.78, 1.0, t));
    float beam = p.x + .39 * p.y - (size.x + .39 * size.y) * (t * 1.22 - .11);
    float streak = lobe(beam / 3.5);
    float sheen = lobe((beam - 13.0) / 42.0);
    float ribbon = lobe((beam + 20.0) / 4.0);
    float hairline = lobe((beam - 2.4) / 1.0);
    float catchLight = lobe(beam / 154.0);
    float band = lobe((edge - 1.8) / 3.5);
    float bevel = lobe((edge - 8.0) / 1.55);
    float halo = lobe(edge / 33.0);
    float runner = lobe((edge - 12.0 - (1.0 - t) * 13.0) / 3.1);
    float ruby = .77 * band + .40 * halo + .41 * bevel
               + (.92 * streak + .38 * ribbon) * (.59 + .41 * halo)
               + .38 * runner * catchLight;
    float glint = .14 * sheen + .17 * streak + .35 * hairline + .08 * ribbon
                + (.58 * band + .45 * bevel + .22 * runner) * catchLight;
    float shade = .24 * lobe((edge - 5.4) / 2.2) + .24 * lobe((beam + 14.0) / 32.0);
    // A luminous octagonal reticle grows to the new frame size. The
    // three small cuts on each approaching shoulder settle at the edge.
    vec2 gap = min(p, size-p);
    float r = mix(.23 * min(size.x,size.y), 3.2, smoothstep(.06,.8,t));
    float chamfer = (gap.x+gap.y-2.*r-18.)*.7071;
    float track = min(edge-r,chamfer);
    float corner = 1.-smoothstep(39.,128.,max(gap.x,gap.y)-r);
    float tick = min(abs(max(gap.x,gap.y)-r-46.),
                     min(abs(max(gap.x,gap.y)-r-55.),abs(max(gap.x,gap.y)-r-64.)));
    float seal = lobe(tick/2.)*lobe((edge-r-6.)/5.);
    float aim = lobe(track/1.75) + .53*lobe((track-6.)/1.14);
    float lamp = lobe(track/13.);
    float signal = smoothstep(.045,.38,t);
    ruby += signal*((.21+.71*corner)*aim + .47*corner*lamp + .63*seal);
    glint += signal*(.59*corner*lobe(track/.72) + .52*seal);
    shade += signal*.21*lobe((track-3.4)/2.5);
    vec3 rgb = enamel(base, shade, ruby, glint, frame * uLight * pulse);

    vec4 result = vec4(rgb * alpha, alpha);
    cogl_color_out = result;
