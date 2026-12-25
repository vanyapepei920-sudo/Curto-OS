# Curto OS Liquid — 0.1 Preview
Independent Ubuntu 24.04 LTS / Kubuntu remix for amd64. Original glass-inspired dark-blue theme.

## Install
Download **Curto-Liquid-amd64** from [Actions](https://github.com/vanyapepei920-sudo/Curto-OS/actions) or numbered ISO parts from [Releases](https://github.com/vanyapepei920-sudo/Curto-OS/releases). Verify SHA256SUMS; concatenate the parts in numerical order if needed. Write the image to a USB drive (erases that USB drive). Boot and launch Install Curto OS.

The wizard configures Wi-Fi (NetworkManager), then offers Liquid, KDE or Xfce offline, and GNOME or Cinnamon online. Calamares handles language, time zone, keyboard, disk partitioning and user account. Plasma is retained as a fallback session. Wi-Fi hardware support depends on firmware. For enterprise Wi-Fi, use the live desktop network panel.

## Build
GitHub Actions verifies the upstream Kubuntu image, remasters it, verifies media checksums and boots BIOS/UEFI in QEMU before publishing a preview. Manual full disk installation testing is still required. Older releases are legacy and do not contain this source replacement.
