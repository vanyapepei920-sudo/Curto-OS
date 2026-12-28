#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
export GNUPGHOME="$work/gnupg"
install -d -m700 "$GNUPGHOME"
trap 'gpgconf --kill gpg-agent || true; rm -rf "$work"' EXIT
printf '%s\n' "$SIGNING_KEY" | gpg --batch --import
unset SIGNING_KEY
fp=$(gpg --list-secret-keys --with-colons | awk -F: '$1=="fpr"{print $10;exit}')
[[ "$fp" =~ ^[0-9A-F]{40}$ ]]
repo="$work/archive"
mkdir -p "$repo"
gh auth setup-git
git -C "$repo" init -b apt-repository
git -C "$repo" remote add origin "https://github.com/$GITHUB_REPOSITORY.git"
refs=$(git -C "$repo" ls-remote --heads origin apt-repository)
if [[ -n "$refs" ]]; then
  git -C "$repo" fetch --no-tags origin apt-repository
  git -C "$repo" checkout -B apt-repository FETCH_HEAD
fi
if [[ -f "$repo/curto-archive-keyring.gpg" ]]; then
  previous=$(gpg --show-keys --with-colons "$repo/curto-archive-keyring.gpg" | awk -F: '$1=="fpr"{print $10;exit}')
  [[ "$previous" == "$fp" ]] || { echo 'Signing key mismatch; refusing unplanned key rotation'; exit 1; }
fi
gpg --batch --export "$fp" > "$repo/curto-archive-keyring.gpg"
printf '%s\n' "$fp" > "$repo/FINGERPRINT"
install -d "$repo/pool/main" "$repo/dists/stable/main/binary-amd64"
for deb in dist/packages/*.deb; do
  target="$repo/pool/main/${deb##*/}"
  if [[ -f "$target" ]]; then
    # Debian versions are immutable once published.
    cmp -s "$deb" "$target" || { echo "Version already published: ${deb##*/}. Increment packaging/VERSION before changing package content."; exit 1; }
  else
    cp "$deb" "$target"
  fi
done
cd "$repo"
idx=dists/stable/main/binary-amd64/Packages
apt-ftparchive packages pool/main > "$idx"
gzip -n -9 -c "$idx" > "$idx.gz"
xz -c "$idx" > "$idx.xz"
rm -f dists/stable/{InRelease,Release,Release.gpg}
apt-ftparchive -o APT::FTPArchive::Release::Origin=CurtoOS -o APT::FTPArchive::Release::Label=CurtoOS -o APT::FTPArchive::Release::Suite=stable -o APT::FTPArchive::Release::Codename=stable -o APT::FTPArchive::Release::Architectures=amd64 -o APT::FTPArchive::Release::Components=main release dists/stable > "$work/Release"
mv "$work/Release" dists/stable/Release
gpg --batch --yes --pinentry-mode loopback --passphrase "$SIGNING_PASSPHRASE" -u "$fp" --clearsign --output dists/stable/InRelease dists/stable/Release
gpg --batch --yes --pinentry-mode loopback --passphrase "$SIGNING_PASSPHRASE" -u "$fp" --armor --detach-sign --output dists/stable/Release.gpg dists/stable/Release
unset SIGNING_PASSPHRASE
gpgv --keyring "$repo/curto-archive-keyring.gpg" dists/stable/InRelease
printf 'Curto OS APT archive — stable, amd64.\nSigning fingerprint: %s\n' "$fp" > README.md
git config user.name 'Curto OS Release Bot'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git add .
git diff --cached --quiet || git commit -m "Publish signed Curto packages from $GITHUB_SHA"
git push origin HEAD:apt-repository
printf 'APT archive published. Signing fingerprint: %s\n' "$fp" >> "$GITHUB_STEP_SUMMARY"
