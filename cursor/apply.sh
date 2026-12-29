#!/bin/bash
set -euo pipefail
theme=CurtoLiquid
config="${XDG_CONFIG_HOME:-$HOME/.config}"
flag="$config/curto-cursor-initialize"
if [[ "${1:-}" == --initialize && ! -e "$flag" ]]; then exit 0; fi
test -s /usr/share/icons/CurtoLiquid/cursors/left_ptr
mkdir -p "$config" "$HOME/.icons/default"
printf '[Icon Theme]\nInherits=%s\n' "$theme" > "$HOME/.icons/default/index.theme"
case "${XDG_CURRENT_DESKTOP:-}" in
  *KDE*|*Plasma*)
    if command -v kwriteconfig6 >/dev/null; then writer=kwriteconfig6; else writer=kwriteconfig5; fi
    if command -v "$writer" >/dev/null; then
      "$writer" --file kcminputrc --group Mouse --key cursorTheme "$theme"
      "$writer" --file kcminputrc --group Mouse --key cursorSize 24
    fi
    if command -v plasma-apply-cursortheme >/dev/null; then plasma-apply-cursortheme "$theme" || true; fi;;
  *XFCE*|*Xfce*)
    if command -v xfconf-query >/dev/null; then
      xfconf-query -c xsettings -p /Gtk/CursorThemeName -s "$theme" 2>/dev/null || xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s "$theme"
      xfconf-query -c xsettings -p /Gtk/CursorThemeSize -s 24 2>/dev/null || xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s 24
    fi;;
  *Cinnamon*|*GNOME*|*Gnome*)
    if command -v gsettings >/dev/null; then
      schema=org.gnome.desktop.interface
      [[ "${XDG_CURRENT_DESKTOP:-}" != *Cinnamon* ]] || schema=org.cinnamon.desktop.interface
      gsettings set "$schema" cursor-theme "$theme"
      gsettings set "$schema" cursor-size 24
    fi;;
esac
rm -f "$flag"
if [[ "${1:-}" != --initialize ]] && command -v notify-send >/dev/null; then
  notify-send 'Curto Liquid' 'Cursor theme applied. Sign out and back in if any applications retain the previous cursor.' || true
fi
