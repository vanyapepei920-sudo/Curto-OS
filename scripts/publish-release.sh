#!/bin/bash
set -euo pipefail
version=$(cat packaging/VERSION)
tag="liquid-$version"
# ISO downloads are distributed exclusively via authenticated Actions artifacts.
a=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID/artifacts" --jq '.artifacts[] | select(.name=="Curto-Liquid-amd64" and .expired==false) | .id')
[[ "$a" =~ ^[0-9]+$ ]]
notes=$(mktemp)
trap 'rm -f "$notes"' EXIT
cat RELEASE-NOTES.md > "$notes"
printf '\n[Download ISO ZIP (GitHub sign-in required)](https://github.com/%s/actions/runs/%s/artifacts/%s)\n' "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID" "$a" >> "$notes"
assets=(SHA256SUMS dist/packages/*.deb dist/packages/CURTO-DEBS.sha256)
if gh release view "$tag" --json isDraft,targetCommitish > /tmp/curto-existing-release.json 2>/dev/null; then
  draft=$(python3 -c 'import json;print(str(json.load(open("/tmp/curto-existing-release.json"))["isDraft"]).lower())')
  target=$(python3 -c 'import json;print(json.load(open("/tmp/curto-existing-release.json"))["targetCommitish"])')
  [[ "$draft" == true && "$target" == "$GITHUB_SHA" ]] || { echo "Release already exists or target changed; refusing to overwrite immutable release." >&2;exit 1; }
  gh release upload "$tag" --clobber "${assets[@]}"
else
  gh release create "$tag" --target "$GITHUB_SHA" --draft --title "Curto OS Liquid $version" --notes-file "$notes" "${assets[@]}"
fi
gh release edit "$tag" --draft=false --latest
gh release view "$tag" --json url,isDraft,isPrerelease
