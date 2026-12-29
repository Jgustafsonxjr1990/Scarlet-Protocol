#version 110
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform vec4 modulation;
uniform float uProgress;
uniform float uStrength;
uniform vec2 uExtent;
uniform vec2 uDirection;
uniform vec4 uFrame;
varying vec2 texcoord0;

void main() {
    vec4 src = texture2D(sampler, texcoord0);
    vec2 p = vec2(texcoord0.x,1.0-texcoord0.y)*uExtent-uFrame.xy;
    float t = clamp(uProgress,0.0,1.0);
    vec2 margin = min(p,uFrame.zw-p);
    float edge = abs(min(margin.x,margin.y));
    vec2 dir = normalize(uDirection);
    vec2 uv = p/uFrame.zw-0.5;
    // Two bright runners follow the front of the turn, leaving a softer
    // reflection in the recessed channel. No channel cycling or full-frame flash.
    float at = dot(uv,dir)+0.5;
    float side = dot(uv,vec2(-dir.y,dir.x));
    float position = mix(-0.18,1.26,smoothstep(0.0,0.72,t));
    float run = at+0.22*side-position;
    float head = 1.0-smoothstep(0.0,0.16,abs(run));
    float streak = smoothstep(-0.6,0.0,run)*(1.0-smoothstep(0.0,0.1,run));
    float leading = smoothstep(0.15,0.98,at);
    float linked = smoothstep(0.018,0.36,src.r-max(src.g,src.b*0.48));
    float metal = mix(0.20,1.0,linked);
    float rim = (1.0-smoothstep(0.8,5.5,edge))*metal;
    float channel = 1.0-smoothstep(0.0,1.7,abs(edge-6.0));
    float halo = exp(-edge/15.0);
    float light = rim*(0.6+0.6*leading+0.65*streak) + channel*0.62*head
        + halo*(0.18+0.24*leading+0.5*streak);
    float weight = uStrength*smoothstep(0.0,0.25,t)*(1.0-smoothstep(0.56,1.0,t));
    vec3 hot = mix(vec3(1.0,0.0,0.318),vec3(1.0,0.71,0.72),head*rim);
    vec3 graphite = src.rgb*(1.0-weight*(0.07+0.13*halo));
    gl_FragColor = vec4(mix(graphite,hot*src.a,clamp(weight*light,0.0,0.98)),src.a);
    gl_FragColor = sourceEncodingToNitsInDestinationColorspace(gl_FragColor*modulation);
    gl_FragColor = nitsToDestinationEncoding(gl_FragColor);
}
