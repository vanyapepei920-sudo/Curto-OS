#!/bin/bash
set -euo pipefail
test -x /usr/bin/calamares.curto-real
test -x /usr/local/sbin/curto-configure
test -f /usr/share/xsessions/xfce.desktop
bash -n /usr/bin/calamares
bash -n /usr/local/sbin/curto-configure
test -x /usr/local/bin/curto-installer
grep -qx 'branding: curto' /etc/calamares/settings.conf
test -f /usr/share/calamares/branding/curto/branding.desc
test -x /usr/lib/curto-vpn/xray
test -s /usr/share/icons/CurtoLiquid/cursors/left_ptr
test -x /usr/bin/curto-session
test -f /usr/share/xsessions/curto.desktop
test -s /usr/share/keyrings/curto-archive-keyring.gpg
test -s /etc/apt/sources.list.d/curto.list
test "$(dpkg-query -W -f='${Version}' curto-suite)" = 1.1.1
curl -fsS --retry 5 --retry-connrefused --max-time 5 http://127.0.0.1:7192/health | grep -qx OK
echo CURTO_LIQUID_LIVE_OK > /dev/ttyS0
