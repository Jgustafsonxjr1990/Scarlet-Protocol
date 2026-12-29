# Prism source tools

The SVGs, CSS, Shell JavaScript and shaders are editable in data/. The gtk and shell directories contain the material generators and checks. The icons directory includes the original vector drawings in glyphs.py and cloud.py. The Qt 6 lens renderer generates the timed fallback frames. Run the scripts on a working copy.

Run tools/shell/panel_finish.py with the theme directory after the material generators. Run tools/shell/navigation.py with the data directory last. It uses rsvg-convert to rebuild the matching GTK masks.
