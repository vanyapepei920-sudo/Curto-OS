# Curto-OS

## [⬇ Скачать Curto-OS 0.5 — 5,37 ГБ](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/curto-0.5-51662638580-1)

Постоянный публичный выпуск GitHub Releases. Регистрация не требуется. Скачайте три файла `Curto-OS.iso.part00`, `Curto-OS.iso.part01`, `Curto-OS.iso.part02` в одну папку. Это части оригинального ISO, без изменений.

**macOS / Linux** — откройте терминал в папке с файлами:

```bash
cat Curto-OS.iso.part00 Curto-OS.iso.part01 Curto-OS.iso.part02 > Curto-OS.iso
```

**Windows (cmd.exe)** — откройте командную строку в папке с файлами:

```bat
copy /b Curto-OS.iso.part00+Curto-OS.iso.part01+Curto-OS.iso.part02 Curto-OS.iso
```

Для объединения нужно около 5,4 ГБ дополнительного свободного пространства. Полученный ISO должен иметь размер 5 370 740 736 байт. Контрольная сумма SHA256 приведена ниже.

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
