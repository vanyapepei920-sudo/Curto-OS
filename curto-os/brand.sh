#!/bin/bash
set -euo pipefail
root=$(realpath "$1")
# Keep the Ubuntu ID, release codename and VERSION_ID for APT and Ubuntu compatibility.
# Change the visible identity without editing the upstream distribution repositories.
cp -L "$root/etc/os-release" "$root/etc/os-release.curto"
sed -i -e 's/^NAME=.*/NAME="Curto-OS"/' -e 's/^PRETTY_NAME=.*/PRETTY_NAME="Curto-OS"/' "$root/etc/os-release.curto"
rm -f "$root/etc/os-release"
mv "$root/etc/os-release.curto" "$root/etc/os-release"
printf 'Curto-OS \\n \\l\n' > "$root/etc/issue"
printf 'Curto-OS\n' > "$root/etc/issue.net"
printf 'Curto-OS\nVersion=0.4\nBase=Kubuntu 24.04.5 LTS\n' > "$root/etc/curto-release"
if [[ -f "$root/etc/lsb-release" ]]; then sed -i 's/^DISTRIB_DESCRIPTION=.*/DISTRIB_DESCRIPTION="Curto-OS"/' "$root/etc/lsb-release"; fi
for dir in "$root/etc/calamares/branding" "$root/usr/share/calamares/branding"; do
  [[ -d "$dir" ]] || continue
  while IFS= read -r -d '' f; do
    sed -i -E '/^[[:space:]]*(productName|shortProductName|versionedName|shortVersionedName|welcomeStyleCalamares):/s/Kubuntu/Curto-OS/g' "$f"
  done < <(find "$dir" -name branding.desc -type f -print0)
done
if [[ -d "$root/usr/share/sddm/themes/breeze" ]]; then
  printf '[General]\nbackground=/usr/share/backgrounds/curto.png\n' > "$root/usr/share/sddm/themes/breeze/theme.conf.user"
fi
