# Curto-OS

Linux-дистрибутив на базе Ubuntu 24.04.5 LTS (Kubuntu), amd64.

## Скачать Curto-OS 0.5

### Полный установочный архив — 5,37 ГБ

**[Скачать полный Curto-OS-0.5-amd64-full-ISO.zip](https://github.com/login?return_to=%2Fvanyapepei920-sudo%2FCurto-OS%2Factions%2Fruns%2F51728963659%2Fartifacts%2F17826845445)** — полный ISO внутри ZIP. Войдите в GitHub, чтобы начать скачивание. Если вы уже вошли, используйте [прямую ссылку на ZIP](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51728963659/artifacts/17826845445).

Архив содержит `Curto-OS-0.5-amd64.iso` и `SHA256SUMS`. Доступен до 25.03.2027. [Страница сборки и Artifacts](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51728963659).

### Скачать без регистрации

[Постоянный релиз 0.5](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.5-51662638580-1) содержит три части полного ISO.

[Автоматический загрузчик для Mac (маленький ZIP, около 1 КБ)](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/Curto-OS-Downloader-macOS.zip) — это отдельный вспомогательный скрипт. Он скачивает все три части и создаёт ISO в Downloads. Для скачивания полного ZIP используйте первый вариант выше.

| Файл | Размер |
| --- | ---: |
| [Curto-OS.iso.part00](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/Curto-OS.iso.part00) | 1,89 ГБ |
| [Curto-OS.iso.part01](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/Curto-OS.iso.part01) | 1,89 ГБ |
| [Curto-OS.iso.part02](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/Curto-OS.iso.part02) | 1,60 ГБ |
| [SHA256SUMS](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/SHA256SUMS) | Контрольная сумма |
| [PARTS.sha256](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1/PARTS.sha256) | Контрольные суммы частей |

[Инструкция](curto-os/README.md) · [Проверенная сборка](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51662638580) · [Версия 0.4](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.4-51619397171-1)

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
