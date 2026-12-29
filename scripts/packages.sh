#!/bin/bash
set -euo pipefail
root=$(realpath "$1")
cleanup() {
  set +e
  for d in run sys proc dev; do mountpoint -q "$root/$d" && umount -R "$root/$d"; done
  for p in etc/resolv.conf usr/sbin/policy-rc.d; do
    rm -f "$root/$p"
    if [[ -e "$root/$p.curto-build" || -L "$root/$p.curto-build" ]]; then mv "$root/$p.curto-build" "$root/$p"; fi
  done
}
for p in etc/resolv.conf usr/sbin/policy-rc.d; do
  if [[ -e "$root/$p" || -L "$root/$p" ]]; then mv "$root/$p" "$root/$p.curto-build"; fi
done
trap cleanup EXIT
cp -L /etc/resolv.conf "$root/etc/resolv.conf"
printf '#!/bin/sh\nexit 101\n' > "$root/usr/sbin/policy-rc.d"
chmod 755 "$root/usr/sbin/policy-rc.d"
for d in dev proc sys; do
  mkdir -p "$root/$d"
  mount --rbind "/$d" "$root/$d"
  mount --make-rslave "$root/$d"
done
mkdir -p "$root/run"
mount -t tmpfs -o size=32m tmpfs "$root/run"
chroot "$root" env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 update
chroot "$root" env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 install -y --no-install-recommends kdialog xfce4 xfce4-terminal xfce4-power-manager network-manager-gnome network-manager-openvpn openbox python3-xlib x11-utils libglib2.0-bin packagekit packagekit-tools plasma-discover plasma-discover-backend-flatpak flatpak python3-pyqt5 gh curl krfb krdc konsole libnotify-bin systemsettings unattended-upgrades pkexec policykit-1-gnome gamemode mangohud mesa-vulkan-drivers power-profiles-daemon pciutils usbutils pavucontrol desktop-file-utils
# Refresh installed userspace packages while preserving the live kernel and installer/boot stack.
mapfile -t existing_holds < <(chroot "$root" apt-mark showhold)
mapfile -t boot_packages < <(chroot "$root" dpkg-query -W -f='${binary:Package}\t${db:Status-Status}\n' | awk '$2=="installed" && $1 ~ /^(linux-(image|modules|headers|generic|virtual|signed|oem)|calamares|casper|grub|shim)/ {print $1}')
new_holds=()
for pkg in "${boot_packages[@]}"; do
  if ! printf '%s\n' "${existing_holds[@]}" | grep -Fxq "$pkg"; then new_holds+=("$pkg"); fi
done
if (("${#new_holds[@]}")); then chroot "$root" apt-mark hold "${new_holds[@]}"; fi
chroot "$root" env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=3 upgrade -y
if (("${#new_holds[@]}")); then chroot "$root" apt-mark unhold "${new_holds[@]}"; fi
chroot "$root" apt-get clean
test -f "$root/usr/share/xsessions/xfce.desktop"
