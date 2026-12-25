#!/bin/bash
set -e
[[ "${XDG_CURRENT_DESKTOP:-}" == *KDE* ]] || exit 0
dir="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$dir"
[[ ! -e "$dir/curto-liquid-applied" ]] || exit 0
plasma-apply-colorscheme CurtoLiquid
kwriteconfig5 --file kwinrc --group Plugins --key blurEnabled true
kwriteconfig5 --file kwinrc --group Plugins --key contrastEnabled true
kwriteconfig5 --file kwinrc --group Effect-Blur --key BlurStrength 12
qdbus org.kde.KWin /KWin reconfigure || true
plasma-apply-wallpaperimage /usr/share/backgrounds/curto-liquid.png || true
touch "$dir/curto-liquid-applied"
