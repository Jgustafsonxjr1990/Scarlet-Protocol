#version 140
// SPDX-License-Identifier: MIT
#include "colormanagement.glsl"
in vec2 texcoord0;
out vec4 fragColor;
uniform float uFold;
uniform float uAxisX;
uniform float uAxisY;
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
    // Project onto the route to the actual task. Compress the leading shoulder
    // first. A reflected line follows the taper back across the glass on return.
    float t = clamp(uFold, 0.0, 1.0);
    vec2 axis = vec2(uAxisX, uAxisY);
    vec2 side = vec2(-axis.y, axis.x);
    vec2 delta = p - .5 * size;
    float depth = max(1.0, dot(abs(axis), size));
    float breadth = max(1.0, dot(abs(side), size));
    float flight = dot(delta, axis) / depth + .5;
    float crossDistance = abs(dot(delta, side));
    float neck = smoothstep(.02, .90, t);
    float taper = mix(.515, .43 - .33 * smoothstep(.04, 1.0, flight), neck);
    float shoulder = crossDistance - taper * breadth;
    float fold = max(shoulder, -edge);
    float pixel = 1.0 / max(.19, 1.0 - t);
    float band = lobe((fold + 2.6 * pixel) / (3.3 * pixel));
    float seam = lobe((fold + 9.5 * pixel) / (1.5 * pixel));
    float backlight = lobe(fold / (19.0 * pixel));
    float path = (flight - 1.10 + 1.35*t) * depth + .11*crossDistance*crossDistance / breadth;
    float moving = lobe(path / (7.0 * pixel));
    float spot = lobe(path / (64.0 * pixel));
    float pulse = smoothstep(.005, .22, t) * (1.0 - smoothstep(.86, 1.0, t));
    float ruby = .88 * band + .50 * backlight + .41 * seam
               + .68 * moving * (.54 + .46 * backlight);
    float glint = .16 * moving + .23 * lobe(path / (1.4 * pixel)) + spot * (.63 * band + .45 * seam + .08);
    float shade = .17 * t + .25 * lobe((fold + 6.0 * pixel) / (2.0 * pixel));
    alpha *= (1.0 - smoothstep(-pixel, pixel, shoulder) * smoothstep(0.0, .14, t))
           * (1.0 - smoothstep(.89, 1.0, t));
    vec3 rgb = enamel(base, shade, ruby, glint, frame * uLight * pulse);

    vec4 result = vec4(rgb * alpha, alpha) * modulation;
    fragColor = nitsToDestinationEncoding(sourceEncodingToNitsInDestinationColorspace(result));
}
