# Curto OS Liquid — 0.7.0 Preview

> **Важно: для скачивания необходимо авторизоваться в аккаунте GitHub.** Если вы ещё не вошли, [войдите в GitHub](https://github.com/login), затем нажмите кнопку ниже.
>
> **Important: you must be signed in to GitHub to download the ISO.** If you are not signed in, [sign in to GitHub](https://github.com/login), then click the download button below.

[![Скачать Curto OS Liquid 0.7.0 — ISO в ZIP, 5.33 GB](https://img.shields.io/badge/DOWNLOAD%20CURTO%20OS-5.33%20GB-1677D2?style=for-the-badge)](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/52354856389/artifacts/18075017912)

**Curto Liquid 0.7.0 · ISO для x86-64 в ZIP-архиве.** Архив доступен до 2027-03-28. После скачивания распакуйте ZIP и проверьте SHA256SUMS.

Independent Ubuntu 24.04 LTS / Kubuntu remix for amd64. Original glass-inspired dark-blue theme.

## Curto Recovery choice — 0.9.1 (next build)

The setup wizard offers a checked-by-default local diagnostics checkbox on the desktop selection screen. Unchecking it disables the localhost:7192 service in the installed system and retains that choice across package upgrades. It can be enabled later in Curto Recovery.

## Curto Recovery — 0.9.0 (next build)

Open [localhost:7192](http://localhost:7192/) on the installed system for the read-only local diagnostics dashboard. Recovery launches a separate desktop app, with administrator confirmation for repairs. The ISO includes the pinned Curto APT archive for future package updates. [Recovery documentation](diagnostics/README.md).

The current download still points to the previous verified ISO until the new build passes.

## Curto VPN — 0.8.0 (next build)

Native VPN and proxy manager. Import standard Happ-compatible links, open subscriptions, Xray JSON outbounds, WireGuard and OpenVPN files. The bundled original upstream Xray-core provides localhost SOCKS5/HTTP proxying; WireGuard/OpenVPN use NetworkManager for system VPN traffic. No provider account is supplied. Encrypted Happ links and system-wide Xray tunneling are not supported. [VPN documentation](vpn/README.md).

The current download still points to the previous verified ISO until the new build passes.

## Curto APT packages — 0.7.0

Six separately installable Debian packages: `curto-cli`, `curto-center`, `curto-store`, `curto-tools`, `curto-exe`, and the `curto-suite` metapackage. The store includes a Curto apps category. Existing applications can be upgraded from our signed APT archive after signing key initialization. See [APT setup and installation](packaging/README.md).

The current download still points to the previous verified ISO until the new build passes.

## Curto EXE Lab & system improvements — 0.6.0

- Independent experimental x86-64 PE32+ interpreter, no Wine or other compatibility runtime. Original demo EXEs, GUI and file association. Limited Win32 APIs; complex Windows apps and games are not supported. [Compatibility notes](compat/README.md).
- System maintenance dashboard, local PCI/USB and service diagnostics, sound settings and cache cleanup with admin confirmation.
- Faster store search, persistent transaction status, more accessible settings layout, and new CLI commands.

## Curto Tools & CLI — 0.5.0

- Resource dashboard, power profiles, GameMode/MangoHud launcher and local diagnostics.
- Native `curto` command suite, shortcuts and Bash completion. See [command reference](tools/README.md).
- Normal Linux tools remain available. Package operations use existing administrator authentication.

## Curto Store — 0.4.0

- Original gaming-style application store with searchable categories and installed status.
- Optional per-user Flathub, APT installation through PackageKit, application updates and system update controls.
- Refreshed Ubuntu userspace packages during ISO build; live kernel and boot stack preserved.

## Curto Setup — 0.3.0

- Custom dark, cyan-accented gaming setup, with original Curto icons and visuals.
- Graphical network and desktop selection. The disk, locale and account stages use the existing mature installation engine, rebranded to Curto OS.
- GameMode, MangoHud and Mesa Vulkan drivers included.

## Curto Settings — 0.6.0

- Support requests to public GitHub Issues, with an explicit confirmation screen.
- In-app ticket chat with automatic refresh, and an operator view for accounts with repository write access. Request remote help and open KDE's client/server from the same app; the computer owner confirms access.
- KDE Desktop Sharing (Krfb) with user-approved connections, on a reachable network; no unattended access or shared admin password.
- Graphical GitHub browser authorization and local user settings without terminal commands.
- Graphical administrator authentication via PolicyKit using the local administrator password.
- Automatic Ubuntu security updates, package updates through Discover and Curto release notifications. Curto-specific DEB updates require user approval.

Existing Curto installations can migrate to the split packages by installing the complete suite; see the APT instructions above.

## Install
Download **Curto-Liquid-amd64** from [Actions](https://github.com/vanyapepei920-sudo/Curto-OS/actions) or numbered ISO parts from [Releases](https://github.com/vanyapepei920-sudo/Curto-OS/releases). Verify SHA256SUMS; concatenate the parts in numerical order if needed. Write the image to a USB drive (erases that USB drive). Boot and launch Install Curto OS.

The wizard configures Wi-Fi (NetworkManager), then offers Liquid, KDE or Xfce offline, and GNOME or Cinnamon online. Calamares handles language, time zone, keyboard, disk partitioning and user account. Plasma is retained as a fallback session. Wi-Fi hardware support depends on firmware. For enterprise Wi-Fi, use the live desktop network panel.

## Build
GitHub Actions verifies the upstream Kubuntu image, remasters it, verifies media checksums and boots BIOS/UEFI in QEMU before publishing a preview. Manual full disk installation testing is still required. Older releases are legacy and do not contain this source replacement.
