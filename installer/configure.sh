#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
/usr/libexec/curto-diagnostics-preference "${2:-on}"
session=plasma
case "$1" in
 liquid) ;;
 curto) session=curto; rm -f /etc/xdg/autostart/curto-liquid.desktop ;;
 kde) rm -f /etc/xdg/autostart/curto-liquid.desktop ;;
 xfce) session=xfce; rm -f /etc/xdg/autostart/curto-liquid.desktop ;;
 gnome) session=gnome; packages="gnome-shell gnome-session nautilus gnome-terminal"; rm -f /etc/xdg/autostart/curto-liquid.desktop ;;
 cinnamon) session=cinnamon; packages="cinnamon-desktop-environment"; rm -f /etc/xdg/autostart/curto-liquid.desktop ;;
 *) exit 2 ;;
esac
if [[ -n ${packages:-} ]]; then
  apt-get -o Acquire::Retries=3 update
  apt-get -o Acquire::Retries=3 install -y --no-install-recommends $packages
fi
session_file="/usr/share/xsessions/$session.desktop"
if [[ ! -f "$session_file" ]]; then session_file="/usr/share/wayland-sessions/$session.desktop"; fi
test -f "$session_file"
install -d -o sddm -g sddm /var/lib/sddm
printf '[Last]\nSession=%s\n' "$session_file" > /var/lib/sddm/state.conf
chown sddm:sddm /var/lib/sddm/state.conf
for home in /home/*; do
  [[ -d "$home" && ! -L "$home" && ! -L "$home/.dmrc" ]] || continue
  printf '[Desktop]\nSession=%s\n' "$session" > "$home/.dmrc"
  chown --reference="$home" "$home/.dmrc"
done
printf 'Desktop=%s\n' "$1" >> /etc/curto-release
rm -f /etc/systemd/system/multi-user.target.wants/curto-live-check.service /etc/systemd/system/curto-live-check.service
