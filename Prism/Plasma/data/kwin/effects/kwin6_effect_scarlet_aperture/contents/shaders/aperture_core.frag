#version 140
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform int textureWidth, textureHeight;
uniform float uPhase, uLight;
uniform vec4 modulation;
in vec2 texcoord0;
out vec4 fragColor;

void main() {
    vec4 src = texture(sampler, texcoord0);
    vec2 size = max(vec2(float(textureWidth), float(textureHeight)), vec2(1.));
    vec2 uv = vec2(texcoord0.x, 1. - texcoord0.y);
    float side = floor(uPhase * .5);
    float t = clamp(uPhase - side * 2., 0., 1.);
    if (side >= 2.) { uv = uv.yx; size = size.yx; }
    if (mod(side, 2.) >= 1.) uv.y = 1. - uv.y;
    vec2 q = min(uv, 1. - uv) * size;
    float d = min(q.x, q.y);
    float beam = (uv.y + .085 * uv.x - mix(-.16, 1.25, t)) * size.y;
    float reflection = exp(-abs(beam) / 32.);
    float edge = exp(-abs(d - 9.) / 14.);
    float core = exp(-abs(beam) / 6.);
    float red = smoothstep(.05, .5, src.r - max(src.g, src.b * .56));
    float strength = uLight * smoothstep(0., .19, t) * (1. - smoothstep(.64, 1., t));
    vec3 glint = vec3(1.,.012,.134) * (edge * (.32 + reflection * .46) + reflection * .125);
    glint += vec3(.98,.47,.52) * (red * .44 + edge * .57) * core;
    src.rgb = min(vec3(src.a), src.rgb + strength * src.a * glint);
    fragColor = sourceEncodingToNitsInDestinationColorspace(src * modulation);
    fragColor = nitsToDestinationEncoding(fragColor);
}
