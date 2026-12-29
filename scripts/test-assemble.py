import pathlib,tempfile,hashlib,subprocess,sys
script=pathlib.Path(__file__).with_name("assemble-iso.py").resolve()
with tempfile.TemporaryDirectory() as tmp:
    p=pathlib.Path(tmp);parts=[b"curto",b"iso",b"sample"]
    sha=lambda x:hashlib.sha256(x).hexdigest()
    lines=[]
    for i,chunk in enumerate(parts):
        name=f"Curto-Liquid-amd64.iso.part{i:02}";(p/name).write_bytes(chunk);lines.append(f"{sha(chunk)}  {name}\n")
    (p/"PARTS.sha256").write_text("".join(lines))
    (p/"SHA256SUMS").write_text(f"{sha(b''.join(parts))}  Curto-Liquid-amd64.iso\n")
    subprocess.run([sys.executable,str(script),tmp],check=True)
    assert (p/"Curto-Liquid-amd64.iso").read_bytes()==b"".join(parts)
    (p/"Curto-Liquid-amd64.iso").unlink();(p/"Curto-Liquid-amd64.iso.part01").write_bytes(b"bad")
    assert subprocess.run([sys.executable,str(script),tmp]).returncode!=0
    assert not (p/"Curto-Liquid-amd64.iso").exists()
print("CURTO_ASSEMBLY_TEST_OK")
