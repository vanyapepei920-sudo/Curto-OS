#!/bin/bash
set -euo pipefail
out="$1"
version=v26.9.9
mkdir -p "$out"
url=https://api.github.com/repos/XTLS/Xray-core/releases/tags/$version
curl --proto '=https' -fLsS --retry 3 "$url" -o "$out/release.json"
python3 - "$out" "$version" <<'PY'
import json,sys,pathlib,re
p=pathlib.Path(sys.argv[1]);data=json.loads((p/'release.json').read_text())
assert data["tag_name"]==sys.argv[2] and not data["draft"]
asset=next(a for a in data["assets"] if a["name"]=="Xray-linux-64.zip")
digest=asset.get("digest","")
assert re.fullmatch(r"sha256:[a-f0-9]{64}",digest), "Missing official release asset digest"
(p/"sha256").write_text(digest[7:]+"  Xray-linux-64.zip\n")
PY
curl --proto '=https' -fLsS --retry 3 "https://github.com/XTLS/Xray-core/releases/download/$version/Xray-linux-64.zip" -o "$out/Xray-linux-64.zip"
(cd "$out" && sha256sum -c sha256)
python3 - "$out" <<'PY'
import zipfile,pathlib,sys
p=pathlib.Path(sys.argv[1])
with zipfile.ZipFile(p/'Xray-linux-64.zip') as z:
    for name in ('xray','geoip.dat','geosite.dat','LICENSE'):
        if name in z.namelist(): (p/name).write_bytes(z.read(name))
    assert (p/'xray').is_file()
PY
if [[ ! -s "$out/LICENSE" ]]; then
  curl --proto '=https' -fLsS --retry 3 "https://raw.githubusercontent.com/XTLS/Xray-core/$version/LICENSE" -o "$out/LICENSE"
fi
chmod 755 "$out/xray"
"$out/xray" version
