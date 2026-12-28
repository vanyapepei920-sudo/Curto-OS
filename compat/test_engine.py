#!/usr/bin/python3
"""Build original PE32+ fixtures without any external Windows runtime."""
import argparse,struct
from pathlib import Path
from engine import PE,CPU,PEError,GuestError
def make_example(messagebox=False,override=None):
    text_rva,ro_rva,id_rva=0x1000,0x2000,0x3000
    msg=b"Hello from Curto EXE!\r\n\0";caption=b"Curto EXE demo\0"
    ro=msg+caption
    modules={"kernel32.dll":["ExitProcess"] if messagebox else ["GetStdHandle","WriteFile","ExitProcess"]}
    if messagebox:modules["user32.dll"]=["MessageBoxA"]
    idata=bytearray(20*(len(modules)+1));iat={}
    def alloc(blob,align=1):
        while len(idata)%align:idata.append(0)
        at=len(idata);idata.extend(blob);return id_rva+at
    for idx,(module,funcs) in enumerate(modules.items()):
        mod=alloc(module.encode()+b"\0")
        names=[alloc(b"\0\0"+n.encode()+b"\0",2) for n in funcs]
        thunk=b"".join(struct.pack("<Q",a) for a in names+[0])
        ilt=alloc(thunk,8);first=alloc(thunk,8)
        struct.pack_into("<IIIII",idata,idx*20,ilt,0,0,mod,first)
        for j,n in enumerate(funcs):iat[n]=first+8*j
    code=bytearray()
    def emit(hexstr):code.extend(bytes.fromhex(hexstr))
    def rel(hexstr,target):
        emit(hexstr);code.extend(struct.pack("<i",target-(text_rva+len(code)+4)))
    def call(n):rel("ff 15",iat[n])
    emit("48 83 ec 38")
    if messagebox:
        emit("31 c9");rel("48 8d 15",ro_rva);rel("4c 8d 05",ro_rva+len(msg));emit("45 31 c9");call("MessageBoxA")
    else:
        emit("b9 f5 ff ff ff");call("GetStdHandle");emit("48 89 c1")
        rel("48 8d 15",ro_rva);emit("41 b8");code.extend(struct.pack("<I",len(msg)-1))
        emit("4c 8d 4c 24 28");emit("48 c7 44 24 20 00 00 00 00");call("WriteFile")
    emit("31 c9");call("ExitProcess")
    if override is not None:code=bytearray(override)
    pe=bytearray(0x800);pe[:2]=b"MZ";struct.pack_into("<I",pe,0x3c,0x80);pe[0x80:0x84]=b"PE\0\0"
    struct.pack_into("<HHIIIHH",pe,0x84,0x8664,3,0,0,0,240,0x22)
    o=0x98
    struct.pack_into("<H",pe,o,0x20b)
    struct.pack_into("<III",pe,o+4,0x200,0x400,0)
    struct.pack_into("<II",pe,o+16,text_rva,text_rva)
    struct.pack_into("<Q",pe,o+24,0x140000000)
    struct.pack_into("<II",pe,o+32,0x1000,0x200)
    struct.pack_into("<HH",pe,o+40,6,0)
    struct.pack_into("<HH",pe,o+48,6,0)
    struct.pack_into("<II",pe,o+56,0x4000,0x200)
    struct.pack_into("<HH",pe,o+68,2 if messagebox else 3,0)
    struct.pack_into("<QQQQ",pe,o+72,0x100000,0x1000,0x100000,0x1000)
    struct.pack_into("<I",pe,o+108,16)
    struct.pack_into("<II",pe,o+120,id_rva,20*(len(modules)+1))
    for i,(name,rva,body,flags) in enumerate([(b".text",text_rva,code,0x60000020),(b".rdata",ro_rva,ro,0x40000040),(b".idata",id_rva,idata,0xc0000040)]):
        assert len(body)<=0x200
        raw=0x200*(i+1);s=o+240+40*i
        struct.pack_into("<8sIIIIIIHHI",pe,s,name,len(body),rva,0x200,raw,0,0,0,0,flags)
        pe[raw:raw+len(body)]=body
    return bytes(pe)
def main():
    p=argparse.ArgumentParser();p.add_argument("--output");a=p.parse_args()
    for box in (False,True):
        data=make_example(box);pe=PE(data);assert not pe.warnings(),pe.warnings()
        code,out,steps=CPU(pe).run()
        assert code==0 and "Hello from Curto EXE!" in out,(code,out)
        if box:assert "Curto EXE demo" in out
        if a.output:
            d=Path(a.output);d.mkdir(parents=True,exist_ok=True)
            (d/("message-box.exe" if box else "hello-console.exe")).write_bytes(data)
    for malformed in (b"not PE",b"MZ"+b"\0"*64):
        try:PE(malformed);raise AssertionError("Invalid image was accepted")
        except PEError:pass
    for op,expected in [(b"\x0f\x0b","Unsupported"),(b"\xeb\xfe","limit")]:
        try:CPU(PE(make_example(override=op)),limit=20).run();raise AssertionError("Unexpected success")
        except GuestError as e:assert expected in str(e),e
    print("CURTO_PE_ENGINE_OK")
if __name__=="__main__":main()
