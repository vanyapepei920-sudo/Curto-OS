#!/bin/bash
set -euo pipefail
version=$(cat packaging/VERSION)
base=https://raw.githubusercontent.com/vanyapepei920-sudo/Curto-OS/apt-repository
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for i in {1..30}; do
  suffix="?release=${GITHUB_RUN_ID:-local}-$i"
  if curl -fsSL --max-time 15 "$base/curto-archive-keyring.gpg$suffix" -o "$tmp/key.gpg" &&
     curl -fsSL --max-time 15 "$base/dists/stable/Release$suffix" -o "$tmp/Release" &&
     curl -fsSL --max-time 15 "$base/dists/stable/Release.gpg$suffix" -o "$tmp/Release.gpg" &&
     curl -fsSL --max-time 15 "$base/dists/stable/main/binary-amd64/Packages$suffix" -o "$tmp/Packages" &&
     [[ "$(gpg --batch --show-keys --with-colons "$tmp/key.gpg" | awk -F: '$1=="fpr"{print $10;exit}')" == 1F4C0EBF63C1D7855C08027CC3916910A8DDDEFD ]] &&
     gpgv --keyring "$tmp/key.gpg" "$tmp/Release.gpg" "$tmp/Release" &&
     python3 - "$tmp" "$version" <<'PY'
import hashlib,sys,pathlib
p=pathlib.Path(sys.argv[1]);version=sys.argv[2]
release=(p/'Release').read_text();data=(p/'Packages').read_bytes()
section=release.split('SHA256:\n',1)[1].split('\nSHA',1)[0]
assert any(line.split()==[hashlib.sha256(data).hexdigest(),str(len(data)),'main/binary-amd64/Packages'] for line in section.splitlines())
pkgs={}
for stanza in data.decode().split('\n\n'):
    fields=dict(line.split(': ',1) for line in stanza.splitlines() if ': ' in line and not line.startswith(' '))
    if fields.get('Version')==version:pkgs[fields.get('Package')]=fields
for name in ('curto-cli','curto-center','curto-store','curto-tools','curto-exe','curto-vpn','curto-diagnostics','curto-cursor','curto-shell','curto-suite'):
    assert name in pkgs,name
print('CURTO_SIGNED_ARCHIVE_OK',version)
PY
  then exit 0; fi
  echo "Waiting for signed APT publication ($i/30)"
  sleep 20
done
echo 'The matching signed APT archive was not published. Release blocked.' >&2
exit 1
