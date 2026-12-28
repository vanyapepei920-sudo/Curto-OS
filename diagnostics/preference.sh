#!/bin/bash
set -euo pipefail
state=${1:-}
root=${2:-/}
[[ "$state" == on || "$state" == off ]] || { echo "Expected on or off" >&2; exit 2; }
root=$(realpath "$root")
[[ -d "$root/etc" ]] || exit 2
marker="$root/etc/curto/diagnostics-disabled"
if [[ "$state" == off ]]; then
  install -d -m755 "$root/etc/curto"
  printf 'disabled by local user\n' > "$marker"
  chmod 644 "$marker"
  systemctl --root="$root" disable curto-diagnostics.service
else
  rm -f "$marker"
  systemctl --root="$root" enable curto-diagnostics.service
fi
