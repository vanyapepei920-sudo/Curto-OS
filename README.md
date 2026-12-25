# Curto-OS

Linux-дистрибутив на базе Ubuntu 24.04.5 LTS (Kubuntu), amd64.

## [⬇ Скачать Curto-OS 0.5 в ZIP — 5,37 ГБ](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51728963659)

Откроется обычная страница GitHub Actions. Войдите в GitHub и в разделе **Artifacts** нажмите **Curto-OS-0.5-amd64-full-ISO**. Внутри ZIP — полный установочный ISO, не загрузчик. Архив доступен до 25.03.2027. GitHub сам перенаправляет запрос на хранилище при скачивании; временный адрес хранилища в README не используется.

[Постоянный публичный выпуск (три части ISO, без регистрации)](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.5-51662638580-1).

[Инструкция по установке](curto-os/README.md).

### Если браузер показывает белый экран (macOS)

Откройте Терминал на Mac и выполните одну команду. Она скачивает проверенный скрипт из этого репозитория, получает публичные части через Releases, собирает ISO и проверяет SHA256. На выходе будет настоящий файл ISO в папке Downloads, без распаковки архива. Нужно около 11 ГБ свободного места. При прерывании сети повторите ту же команду, скачивание возобновится с сохранённых частей.

```bash
tmp=$(mktemp -d) && curl -fL --retry 3 'https://raw.githubusercontent.com/vanyapepei920-sudo/Curto-OS/ba66b0a3c8b56988f0c811503c279bae3afc9e46/Download-Curto-OS.command' -o "$tmp/Download-Curto-OS.command" && bash "$tmp/Download-Curto-OS.command"
```

[Проверка возобновления и контрольной суммы всего ISO](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51731771284).


## Curto-OS Lite

- Xfce без интернета, минимум визуальных эффектов, адаптивный ZRAM.
- Автоматический выбор облегчённого режима на MacBook Pro/Air 2011 и других старых компьютерах. В GRUB можно выбрать Lite или Full.
- Intel HD Graphics 3000 и старые AMD Radeon: в образе проверено наличие модулей i915/radeon и Mesa crocus/r600. Broadcom: `curto-wifi` помогает определить адаптер, `curto-wifi --b43` устанавливает прошивку для совместимых адаптеров через интернет.
- На Intel Mac при включении удерживайте Option (Alt) и выберите EFI Boot, если USB определяется прошивкой. Предварительно сделайте резервную копию. При проблемах с графикой можно попробовать safe graphics.
- Сохранены шесть оболочек, Curto-OS Store, `update`, `curto-hardware`, GameMode и опциональный Windows Space (QEMU/KVM, собственный ISO и лицензия Windows).
- Рекомендуются 4 ГиБ RAM и SSD. Поддерживаются 64-битные Intel/AMD; 32-битные ПК и Apple Silicon не поддерживаются.

## Тестирование

Пройдены BIOS и UEFI в QEMU, а также запуск Xfce на виртуальном Sandy Bridge с 2,5 ГиБ RAM. На момент запуска Xfce в тесте использовалось 504 МиБ памяти; это моментальный снимок, а не тест нагрузки. Физические MacBook, их Wi-Fi, сон, звук и игры не проверены. Изношенный HDD или неисправный GPU могут ограничивать работу.

SHA256 ISO: `b154739a1a2f7f5b8e51d6f002d10431fe3f8270fe5833206483708ce5ae246d`.
