// SPDX-License-Identifier: GPL-3.0-or-later
// Hide only the stock paint while the independent content actor is visible.
// The compositor still owns the real window, animation and completion.
uniform float uOpacity;
// fragment
    cogl_color_out *= uOpacity;
