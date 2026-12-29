// SPDX-License-Identifier: GPL-2.0-or-later

uniform vec2 uMotion, uSize;
uniform vec4 uFrame, uEdges;
uniform float uPower, uWidth, uEcho, uTime, uDeadline, uResize;

// fragment
    vec4 color = cogl_color_out;
    vec2 p = cogl_tex_coord_in[0].xy * uSize - uFrame.xy;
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
    float power = uPower * coasting * (.53 + .47 * speed);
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
    float metal = d < 5.0 ? mix(.46, 1., red) : 1.;
    float lead = (pressure * .77 + .14) * (halo * .46 + rim * .45 + silver * .44);
    float tail = (1. - pressure) * (halo * .26 + wake * .35) * uEcho;
    vec3 reflection = vec3(1.,.018,.16) * (lead + tail) * (.77 + .64 * glint);
    reflection += vec3(1.,.51,.56) * (glint * (rim * .88 + silver * .42) + red * pressure * halo * .27);
    float lane = abs(fract((across+.14*along)*12.-uTime*1.8)-.5);
    float comb = (1.-smoothstep(.025,.075,lane))*exp(-abs(d-10.)*.31);
    reflection += vec3(1.,.23,.32)*comb*(.39+.47*pressure);
    // A vernier follows only the edge being resized. The long marks pick
    // out each fifth division. Keep the center of the client fully readable.
    if (uResize > .5 && d > 0. && d < 38.) {
        float edgeSpeed = q.x < q.y ? (p.x < size.x*.5 ? uEdges.x : uEdges.z)
                                    : (p.y < size.y*.5 ? uEdges.y : uEdges.w);
        float axis = q.x < q.y ? p.y : p.x;
        float tick = abs(fract(axis / 9. + .5)-.5)*9.;
        float major = 1.-smoothstep(.65,1.5,abs(fract(axis / 45. + .5)-.5)*45.);
        float marks = (1.-smoothstep(.36,1.1,tick)) * smoothstep(6.,9.,d) *
                      (1.-smoothstep(13.+major*7.,15.+major*7.,d));
        float shine = .5+.5*cos(axis*.039-uTime*8.);
        float line = exp(-abs(d-6.5)*.78) + .35*exp(-abs(d-23.)*.55);
        float intensity = smoothstep(.012,.37,abs(edgeSpeed));
        reflection += intensity*(vec3(1.,.013,.16)*(line+.22*halo)+
                      vec3(1.,.5,.53)*(marks*(.8+.6*shine)+.4*line*shine));
    }
    color.rgb = min(vec3(color.a), color.rgb + color.a * reflection * power * metal);
    cogl_color_out = color;
