# Curto-OS

Linux-дистрибутив на базе Ubuntu 24.04.5 LTS (Kubuntu), amd64.

## Скачать Curto-OS 0.4

**[Скачать весь ISO в ZIP — 5,36 ГБ](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51619397171/artifacts/17782420756)** — внутри `Curto-OS-0.4-amd64.iso` и SHA256SUMS. Нужен вход в GitHub; доступно до 31.12.2026.

**[Постоянный выпуск 0.4](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.4-51619397171-1)** — три части ISO.

| Файл | Размер |
| --- | ---: |
| [Curto-OS.iso.part00](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.4-51619397171-1/Curto-OS.iso.part00) | 1,89 ГБ |
| [Curto-OS.iso.part01](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.4-51619397171-1/Curto-OS.iso.part01) | 1,89 ГБ |
| [Curto-OS.iso.part02](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.4-51619397171-1/Curto-OS.iso.part02) | 1,58 ГБ |
| [SHA256SUMS](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.4-51619397171-1/SHA256SUMS) | Контрольная сумма |
| [PARTS.sha256](https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.4-51619397171-1/PARTS.sha256) | Контрольные суммы частей |

[Инструкция по объединению и установке](curto-os/README.md) · [Проверенная сборка](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51619397171) · [Предыдущая версия 0.3](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/v0.3)

## Возможности

- Шесть окружений рабочего стола и три режима оформления Plasma.
- Центр управления, магазин приложений Discover и Flatpak.
- ZRAM, GameMode, MangoHud, Vulkan, микрокоды Intel и AMD, аппаратно-зависимые профили питания.
- Команда `update` для обновления APT и Flatpak; `curto-hardware` для диагностики.
- Windows Space — выбираемый компонент установки с интерфейсом для виртуальной машины QEMU/KVM, виртуальным TPM и импортом EXE/MSI. Wine не используется. Требуется собственная лицензия и ISO Windows. Прямой запуск Win32 в Linux не реализован.

Образ протестирован на загрузку в BIOS и UEFI в QEMU, проверены встроенные программы. Полная установка на физические диски, работа Windows-гостя и прирост FPS не проверены. Перед установкой рекомендуется тестирование в виртуальной машине и резервная копия.

SHA256 ISO: `d0c100a8151867ec8b822fd08e53b1039972a42705695d3fb1008a377ee3a72b`.
