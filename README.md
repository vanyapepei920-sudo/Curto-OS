# Curto OS Liquid 1.0.0

<!-- DOWNLOADS:START -->
[![Скачать Curto OS Liquid](https://img.shields.io/badge/DOWNLOAD-CURTO%20OS-1677D2?style=for-the-badge)](https://github.com/vanyapepei920-sudo/Curto-OS/releases/tag/liquid-1.0.0)

**Public release / Публичный релиз:** ISO разделён на части, авторизация не нужна. / ISO parts; no sign-in required.

**[Скачать полный ISO в ZIP / Full ISO ZIP](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/52488250764/artifacts/18131088303)** — 5.37 GB. Требуется авторизация в GitHub / GitHub sign-in required. Доступен до / available until 2027-03-29.
<!-- DOWNLOADS:END -->

Curto OS — независимый Linux-дистрибутив на базе Ubuntu 24.04 LTS / Kubuntu, amd64, с собственным оформлением Liquid и набором системных приложений. / Independent Ubuntu-based Linux distribution for x86-64 computers.

## Возможности / Features

- Liquid, KDE Plasma, Xfce, GNOME и Cinnamon; Wi-Fi в графическом установщике.
- Curto Store, Settings and Support, Tools, CLI, VPN, EXE Lab и Recovery.
- Локальная диагностика [localhost:7192](http://localhost:7192/) — можно отключить во время установки и позже в Curto Recovery.
- Автоматические обновления безопасности Ubuntu; подписанный APT-репозиторий Curto.
- Игровые инструменты GameMode, MangoHud и Mesa Vulkan.

## Установка / Installation

1. Download the ISO ZIP (or all numbered parts and manifests from the public release).
2. Extract the ZIP or run the included `assemble-iso.py` with Python 3 to verify/reassemble the ISO. See [release notes](RELEASE-NOTES.md).
3. Write the verified ISO to a USB drive (erases that USB drive). Back up your computer first.
4. Boot the USB and choose Install Curto OS. Review disk partitioning carefully.

The wizard configures Wi-Fi, desktop and local diagnostics, followed by Calamares locale, disk and user setup. GNOME and Cinnamon need internet. The base system and installed environments depend on upstream drivers and packages.

## Обновления / Updates

The new ISO includes the pinned Curto APT archive. Existing compatible systems can [connect the archive](packaging/README.md).

```bash
sudo apt update
sudo apt upgrade
sudo apt install curto-suite
```

Individual apps: `curto-store`, `curto-center`, `curto-cli`, `curto-tools`, `curto-vpn`, `curto-exe`, `curto-diagnostics`.

## Документация / Documentation

- [Release notes and limitations](RELEASE-NOTES.md)
- [VPN](vpn/README.md) · [EXE Lab](compat/README.md) · [Recovery](diagnostics/README.md) · [CLI](tools/README.md)
- [Signed APT archive](https://github.com/vanyapepei920-sudo/Curto-OS/tree/apt-repository) · [Support Issues](https://github.com/vanyapepei920-sudo/Curto-OS/issues)
- [Builds](https://github.com/vanyapepei920-sudo/Curto-OS/actions) · [Releases](https://github.com/vanyapepei920-sudo/Curto-OS/releases)

## Testing status

Automated package, ISO integrity, BIOS/UEFI live-boot and offline target configuration checks gate the public release. Full physical disk installation and all hardware configurations still need hands-on testing. EXE Lab is limited, Xray is a local proxy, encrypted Happ subscriptions are unsupported, and Recovery is not a full disk backup tool.
