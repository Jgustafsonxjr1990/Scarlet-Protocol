// SPDX-License-Identifier: GPL-3.0-or-later
// Sweep the newly raised surface across the live windows below it. Restrict
// the wipe to the union of their frames. Never move or copy a client.
uniform vec2 uSize, uDirection;
uniform vec4 uFrame, uOverlap, uCover0, uCover1, uCover2, uCover3;
uniform float uPhase, uLight, uContour;
float lobe(float d, float w) {
    float v = d / w;
    return 1. / (1. + v*v);
}
float inCover(vec2 p, vec4 area) {
    vec2 q = min(p-area.xy, area.xy+area.zw-p);
    return step(.01, min(q.x, q.y));
}
// fragment
    vec4 base = cogl_color_out;
    vec2 p = cogl_tex_coord_in[0].xy * uSize;
    vec2 span = max(vec2(1.),uOverlap.zw);
    vec2 uv = (p-uOverlap.xy)/span;
    vec2 basis = vec2(-uDirection.y,uDirection.x);
    float t = smoothstep(.0,1.,uPhase);
    float x = dot(uv-.5,uDirection)+.5;
    float y = clamp(dot(uv-.5,basis)+.5,0.,1.);
    float band = clamp(floor(3.*y),0.,2.);
    float pos = mix(-.23,1.25,t)+.20*(y-.5)+.115*(1.-band);
    float d = (pos-x)*dot(span,abs(uDirection));
    float inside = max(max(inCover(p,uCover0),inCover(p,uCover1)),
                       max(inCover(p,uCover2),inCover(p,uCover3)));
    float gate = mix(1.,smoothstep(-1.2,1.2,d),inside);
    float power = smoothstep(.0,.15,uPhase)*(1.-smoothstep(.74,1.,uPhase))*uLight;
    float beam = lobe(d-2.,1.65);
    float trim = lobe(d-10.,1.25);
    float tail = lobe(d,29.);
    float flare = lobe(y-(1.4*t-.2),.12);
    float light = inside*(.73*tail+.9*beam+.49*trim);
    float glint = inside*(.76*beam+.44*trim*flare+.22*tail*flare);
    // Follow the same optical front around the newly focused frame.
    vec2 q = min(p-uFrame.xy, uFrame.xy+uFrame.zw-p);
    float edge = min(q.x,q.y);
    // Preserve the client's soft shadow outside its chrome.
    power *= smoothstep(-1.,1.,edge);
    float run = dot((p-uFrame.xy)/uFrame.zw-.5,uDirection)+.5;
    float rim = lobe(edge-3.,13.) * uContour;
    float hot = lobe(run-1.3*t+.15,.13);
    light += rim*(.28+.68*hot);
    glint += rim*hot*(.18+.67*lobe(edge-2.5,1.9));
    vec3 rgb = mix(base.rgb,vec3(1.,.006,.14)*base.a,clamp(power*light,0.,1.));
    rgb += vec3(1.,.83,.8)*base.a*glint*power;
    cogl_color_out = vec4(min(rgb,vec3(base.a)),base.a)*gate;
