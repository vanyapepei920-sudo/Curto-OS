#!/bin/bash
set -euo pipefail
version=0.6.0
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
install -Dm755 center/curto-center.py "$root/usr/bin/curto-center"
install -Dm644 compat/engine.py "$root/usr/lib/curto-exe/engine.py"
install -Dm755 compat/curto-exe.py "$root/usr/bin/curto-exe"
install -Dm644 compat/curto-exe.desktop "$root/usr/share/applications/curto-exe.desktop"
python3 compat/test_engine.py --output "$root/usr/share/curto-exe/examples"
install -Dm644 compat/README.md "$root/usr/share/doc/curto-center/exe-compat.md"
install -Dm755 tools/curto.py "$root/usr/bin/curto"
install -Dm755 tools/curto-tools.py "$root/usr/bin/curto-tools"
install -Dm644 tools/curto-tools.desktop "$root/usr/share/applications/curto-tools.desktop"
install -Dm644 tools/curto-completion "$root/usr/share/bash-completion/completions/curto"
install -Dm644 tools/README.md "$root/usr/share/doc/curto-center/commands.md"
for alias in curto-info curto-update curto-doctor curto-game; do ln -s curto "$root/usr/bin/$alias"; done
install -Dm755 store/curto-store.py "$root/usr/bin/curto-store"
install -Dm644 store/curto-store.desktop "$root/usr/share/applications/curto-store.desktop"
install -Dm755 center/curto-admin.sh "$root/usr/libexec/curto-admin"
install -Dm644 center/org.curto.admin.policy "$root/usr/share/polkit-1/actions/org.curto.admin.policy"
install -Dm644 center/curto-center.desktop "$root/usr/share/applications/curto-center.desktop"
install -Dm644 center/curto-notify.desktop "$root/etc/xdg/autostart/curto-notify.desktop"
install -d "$root/usr/share/curto-center" "$root/DEBIAN"
printf '%s\n' "$version" > "$root/usr/share/curto-center/version"
cat > "$root/DEBIAN/control" <<EOF
Package: curto-center
Version: $version
Architecture: all
Maintainer: Curto OS project
Depends: python3, python3-pyqt5, gh, curl, krfb, krdc, konsole, plasma-discover, libnotify-bin, systemsettings, pkexec, packagekit-tools, flatpak, power-profiles-daemon, gamemode, mangohud, network-manager, sudo, pciutils, usbutils, pavucontrol, desktop-file-utils
Section: admin
Priority: optional
Description: Curto OS help, updates and account center
EOF
dpkg-deb --build --root-owner-group "$root" "curto-center_0.6.0_all.deb"
