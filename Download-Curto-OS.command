#!/bin/bash
set -euo pipefail

base='https://github.com/vanyapepei920-sudo/Curto-OS/releases/download/curto-0.5-51662638580-1'
expected='b154739a1a2f7f5b8e51d6f002d10431fe3f8270fe5833206483708ce5ae246d'
dest="${CURTO_DOWNLOAD_DIR:-$HOME/Downloads}"
mkdir -p "$dest"
work="$dest/.curto-0.5-download"
iso="$dest/Curto-OS-0.5-amd64.iso"
hash() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  else sha256sum "$1" | awk '{print $1}'; fi
}
size() { if [[ -f "$1" ]]; then wc -c < "$1" | tr -d '[:space:]'; else echo 0; fi; }
if [[ -f "$iso" ]]; then
  if [[ "$(hash "$iso")" == "$expected" ]]; then printf 'ISO is already downloaded and verified: %s\n' "$iso"; exit 0; fi
  printf 'A different file already exists: %s\nMove it before retrying.\n' "$iso" >&2
  exit 1
fi
if [[ -L "$work" || ( -e "$work" && ! -d "$work" ) ]]; then echo "Unsafe working path: $work" >&2; exit 1; fi
mkdir -p "$work"
# Reserve output files in a private, persistent folder. A failed transfer can be resumed.
if [[ -e "$work/.lock" ]]; then echo "Another download may be active. Close it before restarting." >&2; exit 1; fi
mkdir "$work/.lock"
trap 'rmdir "$work/.lock" 2>/dev/null || true' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
printf 'Curto-OS 0.5: resilient downloading from GitHub Releases.\nAllow about 11 GB free space. If the connection fails, run this script again to resume.\n'
curl -fsSL --retry 4 --retry-delay 3 --connect-timeout 20 -o "$work/PARTS.sha256" "$base/PARTS.sha256"
for i in 00 01 02; do
  name="Curto-OS.iso.part$i"
  part="$work/$name"
  case "$i" in 00|01) target=1887436800;; 02) target=1595867136;; esac
  [[ ! -L "$part" ]] || { echo "Unsafe file: $part" >&2; exit 1; }
  part_hash=$(awk -v n="$name" '$2==n || $2=="*"n {print $1;exit}' "$work/PARTS.sha256")
  [[ "$part_hash" =~ ^[[:xdigit:]]{64}$ ]] || { echo 'Missing expected part checksum.' >&2; exit 1; }
  for attempt in 1 2 3 4 5; do
    bytes=$(size "$part")
    if [[ "$bytes" -eq "$target" ]]; then
      if [[ "$(hash "$part")" == "$part_hash" ]]; then echo "Verified $name"; break; fi
      echo "Checksum of $name failed. Redownloading that part."
      rm -f "$part"
      bytes=0
    elif [[ "$bytes" -gt "$target" ]]; then
      echo "Incorrect partial size. Restarting $name."
      rm -f "$part"
      bytes=0
    fi
    printf '\nDownloading %s from %s / %s bytes (attempt %s of 5)…\n' "$name" "$bytes" "$target" "$attempt"
    if curl -fL --connect-timeout 20 --speed-time 90 --speed-limit 1024 --continue-at - -o "$part" "$base/$name"; then
      if [[ "$(size "$part")" -eq "$target" && "$(hash "$part")" == "$part_hash" ]]; then echo "Verified $name"; break; fi
    fi
    if [[ "$attempt" -eq 5 ]]; then echo "Network interruption. Run the same command again; partial files are retained." >&2; exit 1; fi
    sleep 3
  done
  [[ "$(size "$part")" -eq "$target" && "$(hash "$part")" == "$part_hash" ]] || exit 1
done
printf 'Joining parts and verifying full ISO…\n'
partial="$work/Curto-OS.iso.partial"
[[ ! -L "$partial" ]] || exit 1
cat "$work/Curto-OS.iso.part00" "$work/Curto-OS.iso.part01" "$work/Curto-OS.iso.part02" > "$partial"
[[ "$(hash "$partial")" == "$expected" ]] || { echo 'Final ISO checksum mismatch.' >&2; exit 1; }
mv -n "$partial" "$iso"
[[ ! -e "$partial" ]] || { echo 'Destination already exists; no files overwritten.' >&2; exit 1; }
printf '\nSUCCESS. Verified ISO:\n%s\n' "$iso"
rm -f "$work/Curto-OS.iso.part00" "$work/Curto-OS.iso.part01" "$work/Curto-OS.iso.part02" "$work/PARTS.sha256"
rmdir "$work/.lock"
rmdir "$work" 2>/dev/null || true
trap - EXIT
