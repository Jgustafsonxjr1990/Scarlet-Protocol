#version 140
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform int textureWidth, textureHeight;
uniform vec2 uDirection;
uniform vec4 modulation;
uniform float uTime, uPower;
in vec2 texcoord0;
out vec4 fragColor;

void main() {
    vec4 src = texture(sampler, texcoord0);
    vec2 uv = vec2(texcoord0.x, 1. - texcoord0.y);
    vec2 size = vec2(float(textureWidth), float(textureHeight));
    vec2 q = min(uv, 1. - uv) * size;
    float d = min(q.x, q.y);
    float axis = dot(uv - .5, uDirection) / max(1., dot(uDirection,uDirection)) + .5;
    float width = max(1., dot(size, abs(uDirection)));
    float phase = width * (axis - mix(-.12, 1.16, uTime));
    float band = exp(-abs(phase) / 80.);
    float edge = exp(-abs(d - 14.) / 18.);
    float core = exp(-abs(phase + 9.) / 12.);
    float light = band * (.072 + .43 * edge) + edge * .43 * (1. - axis);
    vec3 glow = vec3(1.,.009,.15) * light + vec3(1.,.49,.51) * core * edge * .68;
    src.rgb = min(vec3(src.a), src.rgb + src.a * glow * uPower * (1. - smoothstep(.52,1.,uTime)));
    fragColor = sourceEncodingToNitsInDestinationColorspace(src * modulation);
    fragColor = nitsToDestinationEncoding(fragColor);
}
