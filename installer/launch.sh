#!/bin/bash
set -euo pipefail
case " $* " in *" --version "*|*" --help "*|*" -v "*) exec /usr/bin/calamares.curto-real "$@";; esac
if (( EUID != 0 )); then
  exec pkexec /usr/bin/calamares "$@"
fi
title="Curto OS Liquid • Установка"
if kdialog --title "$title" --yesno "Подключить Wi-Fi перед установкой? Ethernet и установка без интернета также доступны."; then
  while true; do
    mapfile -t nets < <(nmcli -w 15 -t -e no -f SSID device wifi list --rescan yes | sed '/^$/d' | sort -u)
    options=()
    for network in "${nets[@]}"; do options+=("$network" "$network"); done
    options+=("__manual__" "Ввести имя сети вручную")
    ssid=$(kdialog --title "$title" --menu "Выберите сеть Wi-Fi" "${options[@]}") || break
    if [[ "$ssid" == __manual__ ]]; then ssid=$(kdialog --inputbox "Имя Wi-Fi") || break; fi
    password=$(kdialog --password "Пароль Wi-Fi (пусто для открытой сети)") || break
    args=(-w 45 device wifi connect "$ssid")
    [[ -z "$password" ]] || args+=(password "$password")
    if nmcli "${args[@]}" >/dev/null 2>&1; then
      unset password args; kdialog --title "$title" --msgbox "Wi-Fi подключён."; break
    else
      unset password args
      kdialog --title "$title" --yesno "Не удалось подключиться. Попробовать ещё раз?" || break
    fi
  done
fi
while true; do
  choice=$(kdialog --title "$title" --radiolist "Выберите рабочий стол" \
    liquid "Liquid · KDE Plasma + стеклянная тема (офлайн)" on \
    kde "KDE Plasma · стандартный вид (офлайн)" off \
    xfce "Xfce · быстрый рабочий стол (офлайн)" off \
    gnome "GNOME · загрузка через интернет" off \
    cinnamon "Cinnamon · загрузка через интернет" off) || exit 0
  case "$choice" in
    liquid|kde|xfce) break ;;
    gnome|cinnamon) if timeout 8 getent hosts archive.ubuntu.com >/dev/null; then break; fi; kdialog --sorry "Требуется интернет. Выберите офлайн рабочий стол." ;;
    *) exit 1 ;;
  esac
done
printf 'dontChroot: false\ntimeout: 3600\nscript:\n  - "/usr/local/sbin/curto-configure %s"\n' "$choice" > /etc/calamares/modules/curto.conf
exec /usr/bin/calamares.curto-real "$@"
