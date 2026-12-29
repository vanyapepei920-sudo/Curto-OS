#!/bin/bash
set -euo pipefail
version=$(cat packaging/VERSION)
tag="liquid-$version"
split -b 1800M -d Curto-Liquid-amd64.iso Curto-Liquid-amd64.iso.part
sha256sum Curto-Liquid-amd64.iso.part* > PARTS.sha256
sha256sum -c PARTS.sha256
expected=$(awk '{print $1}' SHA256SUMS)
actual=$(cat Curto-Liquid-amd64.iso.part* | sha256sum | awk '{print $1}')
[[ "$actual" == "$expected" ]]
assets=(Curto-Liquid-amd64.iso.part* SHA256SUMS PARTS.sha256 scripts/assemble-iso.py dist/packages/*.deb dist/packages/CURTO-DEBS.sha256)
if gh release view "$tag" --json isDraft,targetCommitish > /tmp/curto-existing-release.json 2>/dev/null; then
  draft=$(python3 -c 'import json;print(str(json.load(open("/tmp/curto-existing-release.json"))["isDraft"]).lower())')
  target=$(python3 -c 'import json;print(json.load(open("/tmp/curto-existing-release.json"))["targetCommitish"])')
  [[ "$draft" == true && "$target" == "$GITHUB_SHA" ]] || { echo "Release already exists or target changed; refusing to overwrite immutable release." >&2;exit 1; }
  gh release upload "$tag" --clobber "${assets[@]}"
else
  gh release create "$tag" --target "$GITHUB_SHA" --draft --title "Curto OS Liquid $version" --notes-file RELEASE-NOTES.md "${assets[@]}"
fi
gh release edit "$tag" --draft=false --latest
gh release view "$tag" --json url,isDraft,isPrerelease
