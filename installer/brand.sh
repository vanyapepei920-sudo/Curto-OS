#!/bin/bash
set -euo pipefail
root=$(realpath "$1")
dest="$root/usr/share/calamares/branding/curto"
install -d "$dest"
install -m644 installer/branding/branding.desc installer/branding/stylesheet.qss installer/branding/show.qml "$dest/"
rsvg-convert installer/branding/logo.svg -o "$dest/logo.png"
rsvg-convert installer/branding/welcome.svg -o "$dest/welcome.png"
install -d "$root/etc/calamares/branding"
if [[ ! -e "$root/etc/calamares/branding/curto" ]]; then ln -s /usr/share/calamares/branding/curto "$root/etc/calamares/branding/curto"; fi
settings="$root/etc/calamares/settings.conf"
if grep -qE '^[[:space:]]*branding:' "$settings"; then
  sed -i -E 's/^[[:space:]]*branding:.*/branding: curto/' "$settings"
else
  printf '\nbranding: curto\n' >> "$settings"
fi
grep -qx 'branding: curto' "$settings"
install -Dm644 "$dest/logo.png" "$root/usr/share/pixmaps/curto-installer.png"
# Preserve the existing privileged launch command and only replace presentation.
for path in "$root/usr/share/applications" "$root/etc/skel"; do
  [[ -d "$path" ]] || continue
  while IFS= read -r -d '' entry; do
    if grep -qiE '^Exec=.*calamares' "$entry"; then
      sed -i -E '/^(Name|GenericName|Comment)(\[[^]]+\])?=/d; /^Icon=/d; /^\[Desktop Entry\]/a Name=Install Curto OS\nName[ru]=Установить Curto OS\nGenericName=Curto OS Installer\nComment=Install Curto OS Liquid\nIcon=curto-installer' "$entry"
    fi
  done < <(find "$path" -type f -name '*.desktop' -print0)
done
# Brand the distribution entry displayed by the installed GRUB menu.
install -d "$root/etc/default/grub.d"
printf 'GRUB_DISTRIBUTOR="Curto OS"\n' > "$root/etc/default/grub.d/99-curto.cfg"
