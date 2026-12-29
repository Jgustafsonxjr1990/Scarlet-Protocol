#version 140
// SPDX-License-Identifier: MIT
#include "colormanagement.glsl"
in vec2 texcoord0;
out vec4 fragColor;
uniform float uReveal;
uniform sampler2D sampler;
uniform vec4 modulation;
uniform int textureWidth;
uniform int textureHeight;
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

void main() {
    vec2 canvas = max(vec2(1.0), vec2(float(textureWidth), float(textureHeight)));
    vec2 size = max(vec2(1.0), canvas * vec2(uWidth, uHeight));
    vec2 p = (vec2(texcoord0.x, 1.0 - texcoord0.y) - vec2(uLeft, uTop)) * canvas;
    vec2 uv = p / size;
    vec4 src = texture(sampler, texcoord0);
    float edge = edgeDistance(p, size);
    float alpha = src.a;
    vec3 base = src.rgb / max(.0001, alpha);
    float frame = smoothstep(-1.5, .5, edge);
    // Keep glass and shell shadows premultiplied, including at zero opacity.
    // Twin bevels slide apart around a slanted aperture. The width and angle
    // adapt to dialogs and portrait windows without stretching the fine edges.
    float t = clamp(uReveal, 0.0, 1.0);
    float span = min(size.x * .22, size.y * .42);
    float x = p.x - .5 * size.x + (uv.y - .5) * span;
    float distanceToLip = abs(x) - mix(-6.0, .5 * (size.x + span) + 9.0,
                                       smoothstep(0.0, .97, t));
    float shutter = abs(p.y - size.y * .5)
                  - mix(.09, .59, smoothstep(0.0, .46, t)) * size.y;
    float lip = max(distanceToLip, shutter);
    alpha *= 1.0 - smoothstep(-1.0, 2.0, lip);
    float pulse = smoothstep(.025, .20, t) * (1.0 - smoothstep(.72, 1.0, t));
    float path = (x < 0.0 ? uv.y : 1.0 - uv.y) - (1.42*t - .22);
    float spot = lobe(path * 4.7);
    float core = lobe((lip + 2.1) / 3.0);
    float bloom = lobe((lip + 1.5) / 25.0);
    float rail = lobe((lip + 10.0) / 1.45);
    float reflected = lobe((lip + 31.0) / 13.0);
    float edgeRun = lobe((edge - 1.5) / 2.7) * lobe((lip + 20.0) / 130.0);
    float ruby = core * .97 + bloom * .68 + rail * .47 + edgeRun * .86;
    float chrome = lobe((lip + 1.0) / .9) + .40*lobe((lip + 12.0) / .8);
    float glint = .39*chrome + core * (.23 + .94*spot) + rail * .22 + .12*reflected;
    float shade = .26 * reflected + .37 * lobe((lip + 7.5) / 4.5);
    vec3 rgb = enamel(base, shade, ruby, glint, frame * uLight * pulse);

    vec4 result = vec4(rgb * alpha, alpha) * modulation;
    fragColor = nitsToDestinationEncoding(sourceEncodingToNitsInDestinationColorspace(result));
}
