#!/bin/bash
set -euo pipefail
for mode in bios uefi; do
  extra=()
  if [[ $mode == uefi ]]; then
    cp /usr/share/OVMF/OVMF_VARS_4M.fd vars.fd
    extra=(-drive if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd -drive if=pflash,format=raw,unit=1,file=vars.fd)
  fi
  sudo setfacl -m u:"$USER":rw /dev/kvm || true
  qemu-system-x86_64 -machine accel=kvm:tcg -cpu max -smp 2 -m 4096 -nic none -display none -no-reboot -serial file:$mode.log "${extra[@]}" -cdrom Curto-OS-0.5-amd64.iso -boot d &
  pid=$!
  for _ in {1..200}; do
    sleep 3
    if grep -q CURTO_LIVE_OK "$mode.log"; then break; fi
    kill -0 "$pid" || break
  done
  kill "$pid" || true
  wait "$pid" || true
  tail -c 1000 "$mode.log"
  grep -q CURTO_LIVE_OK "$mode.log"
  echo "$mode passed"
done

# Boot the same live image with Sandy Bridge ISA and 2.5 GiB RAM. Wait for the graphical Xfce session.
sudo setfacl -m u:"$USER":rw /dev/kvm || true
qemu-system-x86_64 -machine accel=kvm:tcg -cpu SandyBridge -smp 2 -m 2560 -nic none -display none -vga std -no-reboot -serial file:lite.log \
  -cdrom Curto-OS-0.5-amd64.iso -kernel check/casper/vmlinuz -initrd check/casper/initrd \
  -append 'boot=casper curto.lite=1 curto.test=1 console=ttyS0' &
pid=$!
for _ in {1..220}; do
  sleep 3
  grep -q CURTO_XFCE_OK lite.log 2>/dev/null && break
  kill -0 "$pid" || break
done
kill "$pid" || true
wait "$pid" || true
tail -c 10000 lite.log
grep -q CURTO_XFCE_OK lite.log
echo 'lite graphics passed'
