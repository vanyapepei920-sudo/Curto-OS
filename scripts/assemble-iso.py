#!/usr/bin/env python3
"""Reassemble downloaded Curto release parts, verifying every SHA-256."""
import hashlib, pathlib, re, sys, os
folder=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
def entries(path):
    out=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        m=re.fullmatch(r"([0-9a-f]{64}) [ *]([A-Za-z0-9._-]+)",line)
        if not m:raise ValueError("Invalid checksum manifest")
        out.append((m.group(1),m.group(2)))
    return out
parts=entries(folder/"PARTS.sha256")
expected=entries(folder/"SHA256SUMS")
if len(expected)!=1 or expected[0][1]!="Curto-Liquid-amd64.iso" or not parts:raise ValueError("Invalid ISO manifest")
if [name for _,name in parts]!=[f"Curto-Liquid-amd64.iso.part{i:02}" for i in range(len(parts))]:raise ValueError("Missing or out-of-order parts")
dest=folder/expected[0][1]
if dest.exists():raise FileExistsError("ISO already exists: "+str(dest))
temp=folder/(dest.name+".partial")
total=hashlib.sha256()
created=False
try:
    with temp.open("xb") as out:
        created=True
        for digest,name in parts:
            sha=hashlib.sha256()
            with (folder/name).open("rb") as part:
                while data:=part.read(8*1024*1024):
                    sha.update(data);total.update(data);out.write(data)
            if sha.hexdigest()!=digest:raise ValueError("Damaged part: "+name)
            print("Verified",name,flush=True)
    if total.hexdigest()!=expected[0][0]:raise ValueError("ISO checksum mismatch")
    os.replace(temp,dest);print("Verified ISO:",dest)
except Exception:
    if created and temp.exists():temp.unlink()
    raise
