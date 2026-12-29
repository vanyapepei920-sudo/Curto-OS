# Curto OS Liquid 1.0.0 — first public release

Ubuntu 24.04 LTS based Linux distribution for x86-64 computers, with its own dark Liquid-inspired desktop styling, installer front end, application suite and signed APT archive.

## Download / Скачать

Public release assets: download all numbered ISO parts, PARTS.sha256 and SHA256SUMS. Download assemble-iso.py if you want automatic local reassembly and verification. GitHub limits each release asset to under 2 GiB; the ISO is split into parts to accommodate this limit. A complete ZIP containing the ISO is also provided in GitHub Actions (sign-in required).

Linux / macOS:
```bash
python3 assemble-iso.py
```
Windows (with Python installed):
```powershell
py assemble-iso.py
```
On Linux you can also concatenate the parts and check the hash:
```bash
sha256sum -c PARTS.sha256
cat Curto-Liquid-amd64.iso.part* > Curto-Liquid-amd64.iso
sha256sum -c SHA256SUMS
```

Write the verified ISO to a USB drive using a trusted ISO writer. This erases the selected USB drive. Back up files before installing; boot from the USB and choose Install Curto OS. Read the installer disk choices carefully.

## Included
- Five desktop options: Liquid, KDE Plasma, Xfce offline; GNOME and Cinnamon need internet.
- Graphical Wi-Fi setup, optional local diagnostics portal (localhost:7192), and native authenticated recovery utility.
- Curto Store, Settings and Support, Tools, CLI, experimental EXE Lab, VPN and Recovery.
- Signed APT updates and Ubuntu security updates; Curto package updates available via apt.
- Xray standard proxy profile import and WireGuard/OpenVPN via NetworkManager.

## Validation and known limitations
This release is gated by automated package installation tests, ISO media checksums, BIOS/UEFI live-boot tests, offline target configuration checks, and matching signed APT archive verification. It is the first public release, not a certification of all hardware compatibility.
Full disk installation on physical computers has not been manually verified. Wi-Fi/video hardware and online desktop installs depend on upstream drivers and repositories. Existing Calamares engine is used for partitioning and account setup.
EXE Lab is experimental, not a general Windows compatibility layer. Xray is a local proxy, not a full-system tunnel; Happ encrypted subscriptions are unsupported. VPN credentials/server are not included. Remote support requires consent and network reachability. Recovery repairs packages and services; it does not restore wiped disks or deleted data.
