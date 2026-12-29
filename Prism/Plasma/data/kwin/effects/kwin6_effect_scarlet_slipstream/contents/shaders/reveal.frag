#version 110
// SPDX-License-Identifier: GPL-2.0-or-later
#include "colormanagement.glsl"
uniform sampler2D sampler;
uniform vec4 modulation;
uniform float uProgress;
uniform float uStrength;
uniform vec2 uExtent;
uniform vec4 uFrame;
uniform vec4 uRect0, uRect1, uRect2;
uniform vec4 uSweep0, uSweep1, uSweep2;
varying vec2 texcoord0;

// Signed distance to a moving cover. The cosine follows QEasingCurve.SineCurve.
// On constrained outputs the blade slips across the remaining overlap just
// before the turn. On return the mask is already gone.
float cover(vec2 p, vec4 rect, vec4 sweep, float shrink, float pulse, float pass) {
    if (rect.z < 1.0) return 100000.0;
    vec2 halfSize = rect.zw*0.5;
    vec2 relative = p-rect.xy-halfSize-sweep.xy*pulse-sweep.zw*pass;
    vec2 d = abs(relative)-halfSize*(1.0-shrink*pulse);
    return max(d.x,d.y);
}

void main() {
    vec4 src = texture2D(sampler, texcoord0);
    vec2 p = vec2(texcoord0.x,1.0-texcoord0.y)*uExtent-uFrame.xy;
    float t = clamp(uProgress,0.0,1.0);
    float pulse = 0.5-0.5*cos(t*6.28318530718);
    float d = 100000.0;
    if (t < 0.5) {
        float pass = smoothstep(0.19,0.48,t);
        float a = cover(p,uRect0,uSweep0,0.036,pulse,pass);
        float b = cover(p,uRect1,uSweep1,0.048,pulse,pass);
        float c = cover(p,uRect2,uSweep2,0.060,pulse,pass);
        d = min(a,min(b,c));
    }
    float mask = smoothstep(-1.3,1.5,d);
    vec2 margin = min(p,uFrame.zw-p);
    float edge = abs(min(margin.x,margin.y));
    float weight = uStrength*smoothstep(0.02,0.32,t)*(1.0-smoothstep(0.60,1.0,t));
    // Narrow contact shadow and a reflected ruby line on the newly exposed
    // glass. The upper rim catches a final white-hot glint as it comes forward.
    float sweep = abs(p.x/uFrame.z+0.22*p.y/uFrame.w-mix(-0.35,1.68,t));
    float glint = 1.0-smoothstep(0.0,0.31,sweep);
    float linked = smoothstep(0.018,0.36,src.r-max(src.g,src.b*0.48));
    float metal = mix(0.18,1.0,linked);
    float rim = (1.0-smoothstep(0.8,5.8,edge))*(0.58+0.72*glint)*metal;
    float light = rim + exp(-edge/10.0)*(0.22+0.44*glint) + 0.55*exp(-abs(d)/3.2);
    vec3 hot = mix(vec3(1.0,0.0,0.318),vec3(1.0,0.51,0.56),min(1.0,rim*glint));
    vec3 shade = src.rgb*(1.0-weight*0.44*exp(-abs(d)/16.0));
    vec3 rgb = mix(shade,hot*src.a,clamp(weight*light,0.0,0.96));
    gl_FragColor = vec4(rgb,src.a)*mask;
    gl_FragColor = sourceEncodingToNitsInDestinationColorspace(gl_FragColor*modulation);
    gl_FragColor = nitsToDestinationEncoding(gl_FragColor);
}
