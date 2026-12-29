#!/bin/bash
set -euxo pipefail
export LC_ALL=C
mkdir -p changes/{boot/grub,casper}
sudo unsquashfs -no-progress -d rootfs media/casper/filesystem.squashfs
sudo bash scripts/packages.sh rootfs
sudo mv rootfs/usr/bin/{calamares,calamares.curto-real}
bash packaging/build-debs.sh
sudo install -d rootfs/tmp/curto-packages
sudo cp dist/packages/*.deb rootfs/tmp/curto-packages/
sudo chroot rootfs /bin/bash -c 'dpkg -i /tmp/curto-packages/*.deb'
sudo rm -rf rootfs/tmp/curto-packages
sudo install -Dm644 /dev/null rootfs/etc/skel/.config/curto-cursor-initialize
sudo install -d rootfs/etc/skel/.icons/default
printf '[Icon Theme]\nInherits=CurtoLiquid\n' | sudo tee rootfs/etc/skel/.icons/default/index.theme
sudo test -s rootfs/usr/share/icons/CurtoLiquid/cursors/left_ptr
# Pin the existing permanent project archive key. Never trust a substituted key.
key=$(mktemp)
curl --proto '=https' -fLsS --retry 3 https://raw.githubusercontent.com/vanyapepei920-sudo/Curto-OS/apt-repository/curto-archive-keyring.gpg -o "$key"
fingerprint=$(gpg --batch --show-keys --with-colons "$key" | awk -F: '$1=="fpr"{print $10;exit}')
test "$fingerprint" = 1F4C0EBF63C1D7855C08027CC3916910A8DDDEFD
sudo install -Dm644 "$key" rootfs/usr/share/keyrings/curto-archive-keyring.gpg
rm "$key"
printf '%s\n' 'deb [arch=amd64 signed-by=/usr/share/keyrings/curto-archive-keyring.gpg] https://raw.githubusercontent.com/vanyapepei920-sudo/Curto-OS/apt-repository/ stable main' | sudo tee rootfs/etc/apt/sources.list.d/curto.list
sudo systemctl --root="$(realpath rootfs)" enable curto-diagnostics.service
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | sudo tee rootfs/etc/apt/apt.conf.d/20auto-upgrades
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-center --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-store --self-test
sudo chroot rootfs /usr/bin/curto --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-tools --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-exe --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-vpn --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-repair --self-test
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/bin/curto-shell --self-test
sudo chroot rootfs /usr/bin/curto-exe --run /usr/share/curto-exe/examples/message-box.exe
sudo chroot rootfs update-desktop-database /usr/share/applications
mkdir -p installer-previews
sudo cp rootfs/usr/share/icons/CurtoLiquid/preview.png installer-previews/curto-cursor.png
sudo cp rootfs/tmp/curto-shell-preview.png rootfs/tmp/curto-dock-preview.png rootfs/tmp/curto-launcher-preview.png installer-previews/
sudo rm rootfs/tmp/curto-shell-preview.png rootfs/tmp/curto-dock-preview.png rootfs/tmp/curto-launcher-preview.png
sudo cp rootfs/tmp/curto-store-preview.png installer-previews/
sudo rm rootfs/tmp/curto-store-preview.png
sudo cp rootfs/tmp/curto-tools-preview.png installer-previews/
sudo rm rootfs/tmp/curto-tools-preview.png
sudo cp rootfs/tmp/curto-recovery-preview.png installer-previews/
sudo rm rootfs/tmp/curto-recovery-preview.png
sudo cp rootfs/tmp/curto-vpn-preview.png installer-previews/
sudo rm rootfs/tmp/curto-vpn-preview.png
sudo cp rootfs/tmp/curto-exe-preview.png installer-previews/
sudo rm rootfs/tmp/curto-exe-preview.png
sudo install -Dm755 installer/launch.sh rootfs/usr/bin/calamares
sudo install -Dm755 installer/wizard.py rootfs/usr/local/bin/curto-installer
sudo bash installer/brand.sh rootfs
sudo chroot rootfs env QT_QPA_PLATFORM=offscreen /usr/local/bin/curto-installer --self-test
mkdir -p installer-previews
for i in 0 1 2 3; do sudo cp "rootfs/tmp/curto-installer-$i.png" installer-previews/; sudo rm "rootfs/tmp/curto-installer-$i.png"; done
sudo install -Dm755 installer/configure.sh rootfs/usr/local/sbin/curto-configure
sudo install -Dm755 desktop/liquid.sh rootfs/usr/local/bin/curto-liquid
sudo install -Dm644 desktop/liquid.desktop rootfs/etc/xdg/autostart/curto-liquid.desktop
rsvg-convert desktop/wallpaper.svg -o glass.png
sudo install -Dm644 glass.png rootfs/usr/share/backgrounds/curto-liquid.png
sudo install -Dm644 desktop/CurtoLiquid.colors rootfs/usr/share/color-schemes/CurtoLiquid.colors
printf 'Curto OS Liquid 1.1.1\nBase: Ubuntu 24.04 LTS\n' | sudo tee rootfs/etc/curto-release
sudo sed -i '/^instances:$/a - id: curto\n  module: shellprocess\n  config: curto.conf' rootfs/etc/calamares/settings.conf
sudo sed -i '/^  - shellprocess@logs/i\  - shellprocess@curto' rootfs/etc/calamares/settings.conf
grep -q 'shellprocess@curto' rootfs/etc/calamares/settings.conf
sudo tee rootfs/etc/calamares/modules/curto.conf <<'EOF'
dontChroot: false
timeout: 3600
script:
  - "/usr/local/sbin/curto-configure liquid on"
EOF
# Exercise actual offline target configuration with both diagnostic preferences.
sudo chroot rootfs /usr/local/sbin/curto-configure curto off
sudo grep -qx 'Session=/usr/share/xsessions/curto.desktop' rootfs/var/lib/sddm/state.conf
sudo test -f rootfs/etc/curto/diagnostics-disabled
sudo test ! -L rootfs/etc/systemd/system/multi-user.target.wants/curto-diagnostics.service
sudo chroot rootfs /usr/local/sbin/curto-configure liquid on
sudo install -Dm644 desktop/liquid.desktop rootfs/etc/xdg/autostart/curto-liquid.desktop
sudo test ! -e rootfs/etc/curto/diagnostics-disabled
sudo test -L rootfs/etc/systemd/system/multi-user.target.wants/curto-diagnostics.service
sudo grep -q '^Session=/usr/share/.*plasma.desktop$' rootfs/var/lib/sddm/state.conf
printf 'Curto OS Liquid 1.1.1\nBase: Ubuntu 24.04 LTS\n' | sudo tee rootfs/etc/curto-release
sudo install -Dm755 desktop/live-check.sh rootfs/usr/local/sbin/curto-live-check
sudo install -Dm644 desktop/live-check.service rootfs/etc/systemd/system/curto-live-check.service
sudo mkdir -p rootfs/etc/systemd/system/multi-user.target.wants
sudo ln -s ../curto-live-check.service rootfs/etc/systemd/system/multi-user.target.wants/curto-live-check.service
sudo chroot rootfs /usr/bin/calamares.curto-real --version || true
sudo chroot rootfs dpkg-query -W > changes/casper/filesystem.manifest
sudo du -sx --block-size=1 rootfs | cut -f1 > changes/casper/filesystem.size
sudo mksquashfs rootfs changes/casper/filesystem.squashfs -noappend -no-progress -comp zstd -Xcompression-level 12 -b 1M
sed 's/Kubuntu/Curto OS Liquid/g' media/boot/grub/grub.cfg > changes/boot/grub/grub.cfg
extra=()
if [[ -f media/casper/SHA256SUMS ]] && grep -q filesystem.squashfs media/casper/SHA256SUMS; then
  (cd changes/casper && sha256sum -b filesystem.squashfs) > changes/casper/SHA256SUMS
  extra=(-map changes/casper/SHA256SUMS /casper/SHA256SUMS)
  if [[ -f media/casper/SHA256SUMS.gpg ]]; then extra+=(-rm /casper/SHA256SUMS.gpg --); fi
fi
grep -vE '(casper/(filesystem\.(size|squashfs|manifest)|SHA256SUMS(\.gpg)?)|boot/grub/grub.cfg|boot/grub/i386-pc/eltorito.img|boot.catalog|md5sum.txt)$' media/md5sum.txt > changes/md5sum.txt
(cd changes && md5sum ./casper/filesystem.* ./boot/grub/grub.cfg >> md5sum.txt)
if [[ -f changes/casper/SHA256SUMS ]]; then
  (cd changes && md5sum ./casper/SHA256SUMS >> md5sum.txt)
else
  (cd media && for f in ./casper/SHA256SUMS*; do [[ -f "$f" ]] && md5sum "$f" || true; done >> ../changes/md5sum.txt)
fi
xorriso -indev upstream.iso -outdev Curto-Liquid-amd64.iso \
 -map changes/boot/grub/grub.cfg /boot/grub/grub.cfg \
 -map changes/casper/filesystem.squashfs /casper/filesystem.squashfs \
 -map changes/casper/filesystem.size /casper/filesystem.size \
 -map changes/casper/filesystem.manifest /casper/filesystem.manifest \
 -map changes/md5sum.txt /md5sum.txt "${extra[@]}" -boot_image any replay -commit
xorriso -indev Curto-Liquid-amd64.iso -report_el_torito plain
mkdir check
sudo mount -o loop,ro Curto-Liquid-amd64.iso check
(cd check && md5sum --quiet -c md5sum.txt)
sha256sum Curto-Liquid-amd64.iso > SHA256SUMS
