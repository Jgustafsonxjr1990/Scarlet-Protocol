#version 140
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform vec4 modulation;
uniform vec2 uSize;
uniform vec4 uFrame;
uniform float uTime, uReverse, uWidth, uPower;
in vec2 texcoord0;
out vec4 fragColor;

void main() {
    vec4 src = texture(sampler, texcoord0);
    vec2 p = vec2(texcoord0.x, 1.0 - texcoord0.y) * uSize - uFrame.xy;
    vec2 size = max(vec2(1.0), uFrame.zw);
    vec2 q = min(p, size - p);
    float d = min(q.x, q.y);
    float a = src.a;
    // Two glints split at the near edge and meet at the far edge. Their phase is
    // continuous at all four corners. Keep the existing physical slits dark.
    float x = mix(p.x, size.x - p.x, uReverse);
    float s = (q.y <= q.x ? size.y * .5 + x :
              (x < size.x * .5 ? abs(p.y - size.y * .5) :
              size.x + size.y - abs(p.y - size.y * .5))) / (size.x + size.y);
    float phase = (s - mix(-.1, 1.15, uTime)) * (size.x + size.y);
    float glint = exp(-abs(phase) / 56.0) + .34 * exp(-abs(phase - 110.0) / 23.0);
    float light = exp(-abs(d - 2.8) / max(2., uWidth * .53));
    float link = smoothstep(.018, .47, src.r - max(src.g, src.b * .48));
    float line = exp(-abs(d - 2.5) * .7);
    float power = uPower * smoothstep(.0, .115, uTime) * (1.0 - smoothstep(.55, 1., uTime));
    vec3 reflected = vec3(1., .008, .112) * ((.29 + .88 * glint) * light + line * .65 * glint);
    reflected += vec3(1., .54, .52) * glint * link * (.18 + line * 1.25 + .52 * light);
    // Transparent pixels stay transparent. Never draw a new frame on old slots.
    float metal = (d < 6.0 ? .1 + .9 * link : .66);
    src.rgb = min(vec3(a), src.rgb + reflected * metal * power * a);
    fragColor = sourceEncodingToNitsInDestinationColorspace(src * modulation);
    fragColor = nitsToDestinationEncoding(fragColor);
}
