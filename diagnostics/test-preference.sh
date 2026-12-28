#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
install -Dm644 diagnostics/curto-diagnostics.service "$root/usr/lib/systemd/system/curto-diagnostics.service"
ln -s usr/lib "$root/lib"
install -d "$root/etc/systemd/system" "$root/usr/lib/systemd/system"
printf '[Unit]\nDescription=Test target\n' > "$root/usr/lib/systemd/system/multi-user.target"
bash diagnostics/preference.sh on "$root"
test -L "$root/etc/systemd/system/multi-user.target.wants/curto-diagnostics.service"
test ! -e "$root/etc/curto/diagnostics-disabled"
bash diagnostics/preference.sh off "$root"
test ! -L "$root/etc/systemd/system/multi-user.target.wants/curto-diagnostics.service"
test -f "$root/etc/curto/diagnostics-disabled"
bash diagnostics/preference.sh on "$root"
test -L "$root/etc/systemd/system/multi-user.target.wants/curto-diagnostics.service"
test ! -e "$root/etc/curto/diagnostics-disabled"
echo CURTO_DIAGNOSTICS_PREFERENCE_OK
