#!/bin/bash
set -u
export XDG_CURRENT_DESKTOP=Curto DESKTOP_SESSION=curto XDG_SESSION_DESKTOP=curto
export XCURSOR_THEME=CurtoLiquid XCURSOR_SIZE=24 QT_QPA_PLATFORM=xcb
dbus-update-activation-environment --systemd DISPLAY XAUTHORITY XDG_CURRENT_DESKTOP XDG_SESSION_DESKTOP XCURSOR_THEME XCURSOR_SIZE 2>/dev/null || true
# Keep the independent window manager separate from the Curto shell.
openbox --sm-disable &
wm=$!
agent=""
cleanup() {
  [[ -z "$agent" ]] || kill "$agent" 2>/dev/null || true
  kill "$wm" 2>/dev/null || true
  wait "$wm" 2>/dev/null || true
}
trap cleanup EXIT
for _ in {1..50}; do
  xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | grep -q 'window id #' && break
  kill -0 "$wm" 2>/dev/null || exit 1
  sleep .1
done
if [[ -x /usr/lib/policykit-1-gnome/polkit-gnome-authentication-agent-1 ]]; then
  /usr/lib/policykit-1-gnome/polkit-gnome-authentication-agent-1 &
  agent=$!
fi
curto-cursor-apply --initialize || true
# Start the original shell in the foreground; leaving it signs out this session.
curto-shell
