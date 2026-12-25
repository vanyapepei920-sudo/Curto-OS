# Curto OS Liquid — 0.1 Preview

> **Важно: для скачивания необходимо авторизоваться в аккаунте GitHub.** Если вы ещё не вошли, [войдите в GitHub](https://github.com/login), затем нажмите кнопку ниже.
>
> **Important: you must be signed in to GitHub to download the ISO.** If you are not signed in, [sign in to GitHub](https://github.com/login), then click the download button below.

[![Скачать Curto OS Liquid — ISO в ZIP, 5,34 ГБ](https://img.shields.io/badge/%D0%A1%D0%9A%D0%90%D0%A7%D0%90%D0%A2%D0%AC%20CURTO%20OS%20%E2%86%93-5.34%20GB-1677D2?style=for-the-badge)](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/51817477344/artifacts/17861516511)

**Curto Liquid 0.1 · ISO для x86-64 в ZIP-архиве.** Архив доступен до 25 марта 2027 г. После скачивания распакуйте ZIP и проверьте SHA256SUMS.

Independent Ubuntu 24.04 LTS / Kubuntu remix for amd64. Original glass-inspired dark-blue theme.

## Curto Settings — 0.2.2 (next build)

- Support requests to public GitHub Issues, with an explicit confirmation screen.
- In-app ticket chat with automatic refresh, and an operator view for accounts with repository write access. Request remote help and open KDE's client/server from the same app; the computer owner confirms access.
- KDE Desktop Sharing (Krfb) with user-approved connections, on a reachable network; no unattended access or shared admin password.
- Graphical GitHub browser authorization and local user settings without terminal commands.
- Graphical administrator authentication via PolicyKit using the local administrator password.
- Automatic Ubuntu security updates, package updates through Discover and Curto release notifications. Curto-specific DEB updates require user approval.

The download button above currently points to 0.1 until the new build succeeds. Existing Curto installations can install the new center DEB from the 0.2.2 release using their package manager after verifying CURTO-DEB.sha256.

## Install
Download **Curto-Liquid-amd64** from [Actions](https://github.com/vanyapepei920-sudo/Curto-OS/actions) or numbered ISO parts from [Releases](https://github.com/vanyapepei920-sudo/Curto-OS/releases). Verify SHA256SUMS; concatenate the parts in numerical order if needed. Write the image to a USB drive (erases that USB drive). Boot and launch Install Curto OS.

The wizard configures Wi-Fi (NetworkManager), then offers Liquid, KDE or Xfce offline, and GNOME or Cinnamon online. Calamares handles language, time zone, keyboard, disk partitioning and user account. Plasma is retained as a fallback session. Wi-Fi hardware support depends on firmware. For enterprise Wi-Fi, use the live desktop network panel.

## Build
GitHub Actions verifies the upstream Kubuntu image, remasters it, verifies media checksums and boots BIOS/UEFI in QEMU before publishing a preview. Manual full disk installation testing is still required. Older releases are legacy and do not contain this source replacement.
