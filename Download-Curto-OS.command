#!/bin/bash
set -euo pipefail
base='https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1'
expected='b154739a1a2f7f5b8e51d6f002d10431fe3f8270fe5833206483708ce5ae246d'
dest="${CURTO_DOWNLOAD_DIR:-$HOME/Downloads}"
mkdir -p "$dest"
iso="$dest/Curto-OS-0.5-amd64.iso"
hash() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  else sha256sum "$1" | awk '{print $1}'; fi
}
if [[ -f "$iso" ]]; then
  if [[ "$(hash "$iso")" == "$expected" ]]; then printf 'ISO already downloaded and verified: %s\n' "$iso"; exit 0; fi
  printf 'A different file already exists: %s\nMove it before retrying.\n' "$iso" >&2
  exit 1
fi
work=$(mktemp -d "$dest/.curto-0.5.XXXXXXXX")
cleanup() {
  rm -f "$work/part" "$work/image.partial"
  rmdir "$work" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
printf 'Curto-OS 0.5: downloading three verified public parts.\nAllow at least 8 GB free space.\n'
for i in 00 01 02; do
  printf '\nDownloading part %s of 3…\n' "$((10#$i+1))"
  curl -fL --retry 4 --retry-delay 2 --connect-timeout 20 -o "$work/part" "$base/Curto-OS.iso.part$i"
  cat "$work/part" >> "$work/image.partial"
  rm -f "$work/part"
done
printf 'Verifying SHA-256…\n'
actual=$(hash "$work/image.partial")
if [[ "$actual" != "$expected" ]]; then
  printf 'Checksum mismatch. No ISO was installed or written to a disk.\n' >&2
  exit 1
fi
mv -n "$work/image.partial" "$iso"
if [[ -e "$work/image.partial" ]]; then echo 'Destination already exists; no files overwritten.' >&2; exit 1; fi
printf '\nSUCCESS. Verified ISO:\n%s\n' "$iso"
