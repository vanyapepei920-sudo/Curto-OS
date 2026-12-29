#!/bin/bash
set -euo pipefail
export HOME=$(mktemp -d)
export XDG_CONFIG_HOME="$HOME/.config"
export XDG_CURRENT_DESKTOP=Curto
setsid /usr/bin/curto-session > /tmp/curto-session-test.log 2>&1 &
session=$!
trap 'kill -- -"$session" 2>/dev/null || true; rm -rf "$HOME"' EXIT
/usr/bin/python3 - <<'PY'
import time
from Xlib import display,Xatom
d=display.Display();root=d.screen().root
def atom(name):return d.intern_atom(name)
def check():
    types=set();strut=False
    windows=list(root.query_tree().children)
    for w in list(windows):
        try:windows.extend(w.query_tree().children)
        except Exception:pass
    for w in windows:
        try:
            a=w.get_full_property(atom("_NET_WM_WINDOW_TYPE"),Xatom.ATOM)
            if a:types.update(int(i) for i in a.value)
            s=w.get_full_property(atom("_NET_WM_STRUT_PARTIAL"),Xatom.CARDINAL)
            if s and len(s.value)==12 and s.value[3]>0:strut=True
        except Exception:continue
    return atom("_NET_WM_WINDOW_TYPE_DESKTOP") in types and atom("_NET_WM_WINDOW_TYPE_DOCK") in types and strut
for _ in range(80):
    if check():break
    time.sleep(.25)
else:raise AssertionError("Curto desktop, dock or reserved work area missing")
print("CURTO_X11_SESSION_OK")
PY
kill -0 "$session"
