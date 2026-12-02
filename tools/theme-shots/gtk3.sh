#!/bin/bash
# Render gtk3-widget-factory with a theme from /themes under a virtual display and save one PNG per page.
theme=$1
mkdir -p /usr/share/themes && cp -r /themes/* /usr/share/themes/
Xvfb :9 -screen 0 1500x1000x24 >/dev/null 2>&1 &
sleep 1
export DISPLAY=:9 GTK_THEME=$theme NO_AT_BRIDGE=1
gtk3-widget-factory >/dev/null 2>&1 &
sleep 5
win=$(xdotool search --onlyvisible --class gtk3-widget-factory | head -1)
xdotool windowmove "$win" 0 0 windowsize "$win" 1500 1000 2>/dev/null
sleep 1
import -window root /out/gtk3-$theme-1.png
# the stack switcher sits in the middle of the header bar: Page 1 | Page 2 | Page 3
for page in 2 3; do
  xdotool mousemove $((750 + (page - 2) * 62)) 22 click 1
  sleep 1.5
  import -window root /out/gtk3-$theme-$page.png
done
chmod 644 /out/*.png
