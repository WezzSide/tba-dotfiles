#!/bin/bash
# Render gtk4-widget-factory with a theme from /themes under a virtual display and save one PNG per page.
theme=$1
mkdir -p /usr/share/themes && cp -r /themes/* /usr/share/themes/
Xvfb :9 -screen 0 1500x1000x24 >/dev/null 2>&1 &
sleep 1
export DISPLAY=:9 GTK_THEME=$theme NO_AT_BRIDGE=1 GSK_RENDERER=cairo GDK_BACKEND=x11
gtk4-widget-factory >/dev/null 2>&1 &
sleep 7
win=$(xdotool search --onlyvisible --name 'GTK Widget Factory' | head -1)
xdotool windowmove "$win" 0 0 windowsize "$win" 1500 1000 2>/dev/null; sleep 1
import -window root /out/gtk4-$theme-1.png
# the pages have the shortcuts Alt+1, Alt+2 and Alt+3
for page in 2 3; do
  xdotool key --window "$win" alt+$page
  sleep 2
  import -window root /out/gtk4-$theme-$page.png
done
chmod 644 /out/*.png
