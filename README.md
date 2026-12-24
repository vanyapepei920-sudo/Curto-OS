# Curto-OS

Linux-дистрибутив на базе Ubuntu 24.04.5 LTS (Kubuntu), amd64.

## Скачать Curto-OS 0.5

**[Скачать Curto-OS 0.5 без регистрации](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.5-51662638580-1)** — постоянный выпуск из трёх частей ISO. [Проверка общедоступных ссылок (HTTP 200)](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51672140439).

**[Скачать весь ISO в ZIP — 5,37 ГБ](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51662638580/artifacts/17799626731)** — внутри `Curto-OS-0.5-amd64.iso` и SHA256SUMS. Этот вариант требует входа в GitHub и может выдать 404 без авторизации. Откройте [страницу сборки](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51662638580) в браузере после входа и выберите Curto-OS-amd64 в Artifacts. Архив доступен до 31.12.2026.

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
