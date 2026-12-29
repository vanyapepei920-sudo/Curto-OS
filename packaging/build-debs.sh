#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(cat packaging/VERSION)
export SOURCE_DATE_EPOCH=1798416000
umask 022
out=$(realpath -m "${1:-dist/packages}")
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
start() { root="$tmp/$1"; mkdir -p "$root/DEBIAN"; }
put() { install -D -m "$1" "$2" "$root/$3"; }
finish() {
  local name=$1 deps=$2 description=$3 migrate=${4:-no} arch=${5:-all}
  cat > "$root/DEBIAN/control" <<EOF
Package: $name
Version: $version
Architecture: $arch
Maintainer: Curto OS project <curto@users.noreply.github.com>
Depends: $deps
Section: utils
Priority: optional
Description: $description
EOF
  if [[ "$migrate" == yes ]]; then
    printf 'Breaks: curto-center (<< 0.7.0)\nReplaces: curto-center (<< 0.7.0)\n' >> "$root/DEBIAN/control"
  fi
  find "$root" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
  dpkg-deb --build --root-owner-group "$root" "$out/${name}_${version}_${arch}.deb"
}
start curto-cli
put 755 tools/curto.py usr/bin/curto
put 644 tools/curto-completion usr/share/bash-completion/completions/curto
put 644 tools/README.md usr/share/doc/curto-cli/commands.md
put 755 center/curto-admin.sh usr/libexec/curto-admin
put 644 center/org.curto.admin.policy usr/share/polkit-1/actions/org.curto.admin.policy
for alias in curto-info curto-update curto-doctor curto-game; do ln -s curto "$root/usr/bin/$alias"; done
install -d "$root/usr/share/curto-center"
printf '%s\n' "$version" > "$root/usr/share/curto-center/version"
finish curto-cli 'python3, sudo, apt, network-manager, pkexec, pciutils, usbutils' 'Curto command line and administrative helper' yes
start curto-center
put 755 center/curto-center.py usr/bin/curto-center
put 644 center/curto-center.desktop usr/share/applications/curto-center.desktop
put 644 center/curto-notify.desktop etc/xdg/autostart/curto-notify.desktop
finish curto-center "curto-cli (= $version), python3, python3-pyqt5, gh, curl, krfb, krdc, konsole, plasma-discover, libnotify-bin, systemsettings" 'Curto settings, support and accounts'
start curto-store
put 755 store/curto-store.py usr/bin/curto-store
put 644 store/curto-store.desktop usr/share/applications/curto-store.desktop
finish curto-store 'python3, python3-pyqt5, packagekit-tools, flatpak, plasma-discover' 'Curto graphical application store' yes
start curto-tools
put 755 tools/curto-tools.py usr/bin/curto-tools
put 644 tools/curto-tools.desktop usr/share/applications/curto-tools.desktop
finish curto-tools "curto-cli (= $version), python3, python3-pyqt5, power-profiles-daemon, gamemode, mangohud, pavucontrol" 'Curto diagnostics and gaming tools' yes
start curto-exe
put 644 compat/engine.py usr/lib/curto-exe/engine.py
put 755 compat/curto-exe.py usr/bin/curto-exe
put 644 compat/curto-exe.desktop usr/share/applications/curto-exe.desktop
put 644 compat/README.md usr/share/doc/curto-exe/README.md
python3 compat/test_engine.py --output "$root/usr/share/curto-exe/examples"
finish curto-exe 'python3, python3-pyqt5, desktop-file-utils' 'Experimental original PE32+ application interpreter' yes
start curto-vpn
bash vpn/fetch-core.sh "$tmp/xray"
python3 vpn/test_profiles.py "$tmp/xray/xray"
put 755 vpn/curto-vpn.py usr/bin/curto-vpn
put 644 vpn/profiles.py usr/lib/curto-vpn/profiles.py
put 644 vpn/curto-vpn.desktop usr/share/applications/curto-vpn.desktop
put 755 "$tmp/xray/xray" usr/lib/curto-vpn/xray
for dat in geoip.dat geosite.dat; do if [[ -f "$tmp/xray/$dat" ]]; then put 644 "$tmp/xray/$dat" "usr/lib/curto-vpn/$dat"; fi; done
put 644 "$tmp/xray/LICENSE" usr/share/doc/curto-vpn/xray-LICENSE
put 644 vpn/README.md usr/share/doc/curto-vpn/README.md
finish curto-vpn 'python3, python3-pyqt5, network-manager, network-manager-openvpn, curl' 'Curto VPN and Xray proxy manager' no amd64
start curto-diagnostics
put 644 diagnostics/server.py usr/lib/curto-diagnostics/server.py
put 755 diagnostics/preference.sh usr/libexec/curto-diagnostics-preference
put 755 diagnostics/curto-repair.py usr/bin/curto-repair
put 755 diagnostics/repair-admin.py usr/libexec/curto-repair-admin
put 644 diagnostics/org.curto.repair.policy usr/share/polkit-1/actions/org.curto.repair.policy
put 644 diagnostics/curto-diagnostics.service lib/systemd/system/curto-diagnostics.service
put 644 diagnostics/curto-repair.desktop usr/share/applications/curto-repair.desktop
put 644 diagnostics/curto-portal.desktop usr/share/applications/curto-portal.desktop
put 644 diagnostics/README.md usr/share/doc/curto-diagnostics/README.md
for script in postinst prerm postrm; do put 755 "diagnostics/$script" "DEBIAN/$script"; done
finish curto-diagnostics 'python3, python3-pyqt5, pkexec, init-system-helpers, systemd, desktop-file-utils, xdg-utils' 'Local read-only diagnosis and authenticated repair'
start curto-cursor
/usr/bin/python3 cursor/build-theme.py "$root/usr/share/icons/CurtoLiquid"
put 755 cursor/apply.sh usr/bin/curto-cursor-apply
put 644 cursor/curto-cursor.desktop usr/share/applications/curto-cursor.desktop
put 644 cursor/curto-cursor-init.desktop etc/xdg/autostart/curto-cursor-init.desktop
put 644 cursor/README.md usr/share/doc/curto-cursor/README.md
finish curto-cursor 'desktop-file-utils' 'Original Curto Liquid Xcursor theme'
start curto-shell
put 755 shell/curto-shell.py usr/bin/curto-shell
put 755 shell/session.sh usr/bin/curto-session
put 644 shell/curto-session.desktop usr/share/xsessions/curto.desktop
put 644 shell/README.md usr/share/doc/curto-shell/README.md
finish curto-shell "curto-cursor (= $version), python3, python3-pyqt5, python3-xlib, openbox, x11-utils, libglib2.0-bin, policykit-1-gnome, network-manager-gnome, xdg-utils" 'Curto independent X11 desktop shell (beta)'
start curto-suite
finish curto-suite "curto-cli (= $version), curto-center (= $version), curto-store (= $version), curto-tools (= $version), curto-exe (= $version), curto-vpn (= $version), curto-diagnostics (= $version), curto-cursor (= $version), curto-shell (= $version)" 'Complete Curto application suite'
(cd "$out" && sha256sum curto-*_"$version"_*.deb > CURTO-DEBS.sha256 && sha256sum -c CURTO-DEBS.sha256)
