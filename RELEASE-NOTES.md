# Curto OS Liquid 1.1.1 — desktop beta

Ubuntu 24.04 LTS based Linux distribution for x86-64 computers, with its own dark Liquid-inspired desktop styling, installer front end, application suite and signed APT archive.

## Download / Скачать

You must sign in to GitHub to download the complete ZIP containing the ISO from GitHub Actions. Use the main download button in the project README. No public split ISO assets are distributed.

Extract the ZIP and verify SHA256SUMS before using the ISO.

Linux / macOS:
```bash
sha256sum -c SHA256SUMS
```

Write the verified ISO to a USB drive using a trusted ISO writer. This erases the selected USB drive. Back up files before installing; boot from the USB and choose Install Curto OS. Read the installer disk choices carefully.

## New in 1.1.1
- Curto (beta): original X11 shell, Openbox window manager, searchable icon-grid menu, workspace switcher, quick settings and task dock.
- Original Curto Liquid Xcursor theme, 24–64 px, animation and desktop settings integration.

## Included
- Six desktop options: Curto (Beta), Liquid, KDE Plasma, Xfce offline; GNOME and Cinnamon need internet.
- Graphical Wi-Fi setup, optional local diagnostics portal (localhost:7192), and native authenticated recovery utility.
- Curto Store, Settings and Support, Tools, CLI, experimental EXE Lab, VPN and Recovery.
- Signed APT updates and Ubuntu security updates; Curto package updates available via apt.
- Xray standard proxy profile import and WireGuard/OpenVPN via NetworkManager.

## Validation and known limitations
This release is gated by automated package installation tests, ISO media checksums, BIOS/UEFI live-boot tests, offline target configuration checks, and matching signed APT archive verification. It is a maintenance release, not a certification of all hardware compatibility.
Full disk installation on physical computers has not been manually verified. Wi-Fi/video hardware and online desktop installs depend on upstream drivers and repositories. Existing Calamares engine is used for partitioning and account setup.
EXE Lab is experimental, not a general Windows compatibility layer. Xray is a local proxy, not a full-system tunnel; Happ encrypted subscriptions are unsupported. VPN credentials/server are not included. Remote support requires consent and network reachability. Recovery repairs packages and services; it does not restore wiped disks or deleted data.
