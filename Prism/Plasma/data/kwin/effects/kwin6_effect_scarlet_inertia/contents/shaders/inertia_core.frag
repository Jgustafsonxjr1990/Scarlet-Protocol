#version 140
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform vec4 modulation;
uniform vec2 uMotion, uSize;
uniform vec4 uFrame;
uniform float uPower, uWidth, uEcho, uTime, uDeadline;
in vec2 texcoord0;
out vec4 fragColor;
void main() {
    vec4 color = texture(sampler, texcoord0);
    vec2 p = vec2(texcoord0.x, 1.0 - texcoord0.y) * uSize - uFrame.xy;
    vec2 size = max(vec2(1.0), uFrame.zw);
    vec2 q = min(p, size-p);
    float d = min(q.x, q.y);
    float coasting = smoothstep(.0, .93, uDeadline - uTime);
    float speed = min(1., length(uMotion));
    vec2 dir = uMotion / max(.16, length(uMotion));
    vec2 uv = p / size - .5;
    float along = dot(uv, dir);
    float across = dot(uv, vec2(-dir.y, dir.x));
    float pressure = smoothstep(-.35, .5, along);
    float power = uPower * coasting * (.36 + .64 * speed);
    float halo = exp(-abs(d - 3.) / (uWidth * (.39 + .35 * speed)));
    float rim = exp(-abs(d - 2.9) * .56);
    float silver = exp(-abs(d - 7.7) * .84);
    float wake = exp(-abs(d - 11.0 - 6.0 * (1. - coasting)) * .31);
    // Oblique lines of reflected light slide over the metal as it moves.
    // No displacement of the contents or the alpha channel.
    float phase = (across + along * .42) * 2.8 - .62 * uTime;
    float beam = abs(fract(phase) - .5);
    float glint = exp(-beam * 13.) + .38 * exp(-abs(beam - .106) * 65.);
    float red = smoothstep(.045, .47, color.r - max(color.g, color.b * .52));
    float metal = d < 5.0 ? mix(.055, 1., red) : 1.;
    float lead = (pressure * .77 + .14) * (halo * .46 + rim * .45 + silver * .44);
    float tail = (1. - pressure) * (halo * .26 + wake * .35) * uEcho;
    vec3 reflection = vec3(1.,.018,.16) * (lead + tail) * (.77 + .64 * glint);
    reflection += vec3(1.,.51,.56) * (glint * (rim * .88 + silver * .42) + red * pressure * halo * .27);
    color.rgb = min(vec3(color.a), color.rgb + color.a * reflection * power * metal);
    fragColor = sourceEncodingToNitsInDestinationColorspace(color * modulation);
    fragColor = nitsToDestinationEncoding(fragColor);
}
