#!/usr/bin/python3
"""Independent, bounded PE32+/x64 interpreter. No native guest code or guest host I/O."""
import struct,time,os,stat
from pathlib import Path
MAX_FILE=64*1024*1024
MAX_IMAGE=64*1024*1024
STACK=0x700000000000
HEAP=0x600000000000
STUB=0x7fff00000000
EXIT=STUB-8
MASK=(1<<64)-1
KERNEL={"ExitProcess","GetStdHandle","WriteFile","WriteConsoleA","WriteConsoleW","GetLastError","SetLastError","GetCommandLineA","GetCommandLineW","GetModuleHandleA","GetModuleHandleW","GetProcessHeap","HeapAlloc","HeapFree","IsDebuggerPresent","GetCurrentProcessId","GetTickCount64","lstrlenA","lstrlenW","Sleep"}
USER={"MessageBoxA","MessageBoxW"}
class PEError(Exception):pass
class GuestError(Exception):pass
def require(x,msg):
    if not x:raise PEError(msg)
def unpack(fmt,data,offset):
    n=struct.calcsize(fmt)
    require(0<=offset<=len(data)-n,"Truncated PE structure")
    return struct.unpack_from(fmt,data,offset)[0]
def u16(d,o):return unpack("<H",d,o)
def u32(d,o):return unpack("<I",d,o)
def u64(d,o):return unpack("<Q",d,o)
def signed(v,bits):
    return v-(1<<bits) if v&(1<<(bits-1)) else v
def safe_text(s):
    return "".join(c if c in "\n\t" or (ord(c)>=32 and ord(c)!=127 and not 0x80<=ord(c)<=0x9f) else "�" for c in s)
def supported(module,name):
    return (module in ("kernel32.dll","kernelbase.dll") and name in KERNEL) or (module=="user32.dll" and name in USER)
class PE:
    def __init__(self,data):
        require(len(data)<=MAX_FILE and len(data)>=64 and data[:2]==b"MZ","Not a supported MZ/PE executable")
        p=u32(data,0x3c);require(p<=len(data)-24 and data[p:p+4]==b"PE\0\0","Missing PE signature")
        self.machine=u16(data,p+4);require(self.machine==0x8664,"Only Windows x86-64 PE32+ is supported")
        count=u16(data,p+6);opt_size=u16(data,p+20);self.dll=bool(u16(data,p+22)&0x2000)
        require(1<=count<=96 and opt_size>=112 and p+24+opt_size+count*40<=len(data),"Invalid PE headers")
        o=p+24
        require(u16(data,o)==0x20b,"Only PE32+ is supported")
        self.entry=u32(data,o+16);self.base=u64(data,o+24);size=u32(data,o+56);headers=u32(data,o+60)
        require(0<size<=MAX_IMAGE and 0<headers<=min(len(data),size),"Image size is outside runtime limits")
        require(0x10000<=self.base and self.base+size<HEAP,"Unsupported image base")
        self.image=bytearray(size);self.image[:headers]=data[:headers];self.sections=[]
        for i in range(count):
            s=o+opt_size+40*i
            name=data[s:s+8].split(b"\0",1)[0].decode("ascii","replace")
            vs,rva,rs,rp=u32(data,s+8),u32(data,s+12),u32(data,s+16),u32(data,s+20)
            span=max(vs,rs);flags=u32(data,s+36)
            require(rva<=size and span<=size-rva,"Section outside the image")
            if rs:
                require(rp<=len(data) and rs<=len(data)-rp,"Section data outside file")
                self.image[rva:rva+rs]=data[rp:rp+rs]
            self.sections.append((name,rva,span,flags))
        n=min(u32(data,o+108),16,(opt_size-112)//8)
        self.dirs=[(u32(data,o+112+8*i),u32(data,o+116+8*i)) for i in range(n)]
        self.imports=[];self.stubs={}
        self.parse_imports()
    @classmethod
    def from_file(cls,path):
        fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
        with os.fdopen(fd,"rb") as h:
            info=os.fstat(h.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_size<=MAX_FILE,"Choose a regular EXE file up to 64 MiB")
            data=h.read(MAX_FILE+1)
        return cls(data)
    def cstr(self,rva,limit=512):
        require(0<=rva<len(self.image),"Import string outside image")
        end=self.image.find(b"\0",rva,min(len(self.image),rva+limit))
        require(end!=-1,"Unterminated import string")
        return bytes(self.image[rva:end]).decode("ascii","replace")
    def directory(self,i):return self.dirs[i] if i<len(self.dirs) else (0,0)
    def parse_imports(self):
        rva,size=self.directory(1)
        if not rva:return
        require(size>=20 and rva+size<=len(self.image),"Invalid import directory")
        for idx in range(min(size//20,512)):
            p=rva+idx*20;ilt=u32(self.image,p);name=u32(self.image,p+12);iat=u32(self.image,p+16)
            if not any(self.image[p:p+20]):return
            require(name and iat,"Invalid import descriptor")
            module=self.cstr(name).lower();lookup=ilt or iat
            for j in range(2048):
                value=u64(self.image,lookup+8*j)
                if value==0:break
                symbol="#"+str(value&0xffff) if value&(1<<63) else self.cstr(value+2)
                require(len(self.imports)<2048,"Too many imports")
                dest=iat+8*j;require(dest+8<=len(self.image),"Invalid IAT address")
                ptr=STUB+16*len(self.imports)
                self.imports.append((module,symbol));self.stubs[ptr]=(module,symbol)
                struct.pack_into("<Q",self.image,dest,ptr)
            else:raise PEError("Unterminated import table")
        raise PEError("Missing import directory terminator")
    def executable(self,address):
        r=address-self.base
        return any(v<=r<v+s and flags&0x20000000 for _,v,s,flags in self.sections)
    def warnings(self):
        w=[]
        if self.dll:w.append("DLL libraries cannot be launched")
        if self.directory(14)[0]:w.append(".NET/CLR runtime is not implemented")
        if self.directory(9)[0]:w.append("TLS callbacks are not implemented")
        if not self.executable(self.base+self.entry):w.append("Entry point is not in executable memory")
        bad=[m+"!"+n for m,n in self.imports if not supported(m,n)]
        if bad:w.append("Unsupported imports: "+", ".join(bad[:30])+(" …" if len(bad)>30 else ""))
        return w
class CPU:
    def __init__(self,pe,limit=200000,seconds=4):
        self.pe=pe;self.r=[0]*16;self.r[4]=STACK+1024*1024;self.rip=pe.base+pe.entry
        self.stack=bytearray(1024*1024);self.heap=bytearray(1024*1024);self.hpos=0
        self.limit=limit;self.deadline=time.monotonic()+seconds;self.steps=0;self.ended=False;self.code=0
        self.output=[];self.outlen=0;self.last_error=0
        self.cf=self.zf=self.sf=self.of=self.pf=False
        self.push(EXIT)
    def region(self,a,n):
        if not (0<=n<=MAX_IMAGE):raise GuestError("Memory access exceeds limit")
        for base,data in ((self.pe.base,self.pe.image),(STACK,self.stack),(HEAP,self.heap)):
            k=a-base
            if 0<=k<=len(data) and n<=len(data)-k:return data,k
        raise GuestError("Invalid guest memory address 0x%x"%a)
    def get(self,a,n):
        d,k=self.region(a,n);return bytes(d[k:k+n])
    def put(self,a,b):
        d,k=self.region(a,len(b));d[k:k+len(b)]=b
    def mem(self,a,width):return int.from_bytes(self.get(a,width//8),"little")
    def setmem(self,a,width,v):self.put(a,(v&((1<<width)-1)).to_bytes(width//8,"little"))
    def fetch(self,n=1):
        for i in range(n):
            if not self.pe.executable(self.rip+i):raise GuestError("Execution outside code sections")
        v=int.from_bytes(self.get(self.rip,n),"little");self.rip+=n;return v
    def push(self,v):
        self.r[4]=(self.r[4]-8)&MASK;self.setmem(self.r[4],64,v)
    def pop(self):
        v=self.mem(self.r[4],64);self.r[4]=(self.r[4]+8)&MASK;return v
    def alloc(self,n):
        if n<0 or n>len(self.heap):return 0
        start=(self.hpos+15)&~15
        if start+n>len(self.heap):return 0
        self.hpos=start+max(n,1);return HEAP+start
    def reg(self,i,width):return self.r[i]&((1<<width)-1)
    def setreg(self,i,w,v):
        v&=(1<<w)-1
        self.r[i]=v if w in (32,64) else ((self.r[i]&~((1<<w)-1))|v)&MASK
    def modrm(self,rex):
        b=self.fetch();mod=b>>6;ext=(b>>3)&7;reg=ext+(8 if rex&4 else 0);rm=b&7
        if mod==3:return reg,("reg",rm+(8 if rex&1 else 0)),ext
        disp=0;base=0
        if rm==4:
            sib=self.fetch();scale=1<<(sib>>6);i=(sib>>3)&7;k=sib&7
            if i!=4 or rex&2:base=self.r[i+(8 if rex&2 else 0)]*scale
            if mod==0 and k==5:disp=signed(self.fetch(4),32)
            else:base+=self.r[k+(8 if rex&1 else 0)]
        elif mod==0 and rm==5:return reg,("rip",signed(self.fetch(4),32)),ext
        else:base=self.r[rm+(8 if rex&1 else 0)]
        if mod==1:disp+=signed(self.fetch(),8)
        if mod==2:disp+=signed(self.fetch(4),32)
        return reg,("mem",(base+disp)&MASK),ext
    def addr(self,o):
        if o[0]=="rip":return (self.rip+o[1])&MASK
        if o[0]=="mem":return o[1]
        raise GuestError("Expected memory operand")
    def val(self,o,w):return self.reg(o[1],w) if o[0]=="reg" else self.mem(self.addr(o),w)
    def assign(self,o,w,v):
        if o[0]=="reg":self.setreg(o[1],w,v)
        else:self.setmem(self.addr(o),w,v)
    def flags(self,w,a,b,kind):
        mask=(1<<w)-1;a&=mask;b&=mask
        if kind=="add":r=a+b;self.cf=r>mask;self.of=bool((~(a^b)&(a^r))&(1<<(w-1)))
        elif kind=="sub":r=a-b;self.cf=a<b;self.of=bool(((a^b)&(a^r))&(1<<(w-1)))
        else:
            r={"xor":a^b,"and":a&b,"or":a|b}[kind];self.cf=self.of=False
        r&=mask;self.zf=r==0;self.sf=bool(r&(1<<(w-1)));self.pf=(r&255).bit_count()%2==0;return r
    def cond(self,k):
        return [self.of,not self.of,self.cf,not self.cf,self.zf,not self.zf,self.cf or self.zf,not(self.cf or self.zf),self.sf,not self.sf,self.pf,not self.pf,self.sf!=self.of,self.sf==self.of,self.zf or self.sf!=self.of,not self.zf and self.sf==self.of][k]
    def emit(self,s):
        s=safe_text(s)
        n=min(len(s),65536-self.outlen)
        if n>0:self.output.append(s[:n]);self.outlen+=n
    def string(self,a,wide=False):
        if not a:return ""
        step=2 if wide else 1;buf=bytearray()
        for i in range(4096):
            b=self.get(a+i*step,step)
            if b==b"\0"*step:return bytes(buf).decode("utf-16-le" if wide else "cp1252","replace")
            buf.extend(b)
        raise GuestError("Guest string exceeds limit")
    def api(self,module,n):
        if not supported(module,n):raise GuestError("Unsupported Win32 import: "+module+"!"+n)
        a,b,c,d=self.r[1],self.r[2],self.r[8],self.r[9];ret=0
        if n=="ExitProcess":self.ended=True;self.code=a&0xffffffff;return
        if n=="GetStdHandle":ret={0xfffffff5:1,0xfffffff4:2}.get(a&0xffffffff,MASK)
        elif n in ("WriteFile","WriteConsoleA","WriteConsoleW"):
            if a not in (1,2) or c>32768:ret=0;self.last_error=6
            else:
                wide=n=="WriteConsoleW";raw=self.get(b,c*(2 if wide else 1))
                self.emit(raw.decode("utf-16-le" if wide else "cp1252","replace"))
                if d:self.setmem(d,32,c)
                ret=1
        elif n.startswith("MessageBox"):
            wide=n.endswith("W");self.emit("\n[Windows message: "+self.string(c,wide)+"]\n"+self.string(b,wide)+"\n");ret=1
        elif n=="GetLastError":ret=self.last_error
        elif n=="SetLastError":self.last_error=a&0xffffffff
        elif n.startswith("GetCommandLine"):
            raw=("program.exe\0").encode("utf-16-le" if n.endswith("W") else "ascii");ret=self.alloc(len(raw))
            if ret:self.put(ret,raw)
        elif n.startswith("GetModuleHandle"):ret=self.pe.base if a==0 else 0
        elif n=="GetProcessHeap":ret=HEAP
        elif n=="HeapAlloc":ret=self.alloc(c) if a==HEAP else 0
        elif n=="HeapFree":ret=1 if a==HEAP and HEAP<=c<HEAP+len(self.heap) else 0
        elif n=="GetCurrentProcessId":ret=1
        elif n=="GetTickCount64":ret=self.steps
        elif n.startswith("lstrlen"):ret=len(self.string(a,n.endswith("W")))
        elif n in ("Sleep","IsDebuggerPresent"):ret=0
        self.r[0]=ret&MASK
    def step(self):
        if self.rip==EXIT:self.ended=True;self.code=self.r[0]&0xffffffff;return
        if self.rip in self.pe.stubs:
            self.api(*self.pe.stubs[self.rip])
            if not self.ended:self.rip=self.pop()
            return
        start=self.rip;rex=0;w=32;op=self.fetch()
        if op==0x66:w=16;op=self.fetch()
        if 0x40<=op<=0x4f:rex=op&15;op=self.fetch()
        if rex&8:w=64
        if op==0x90:return
        if op==0xf3:
            if self.fetch(3)!=0xfa1e0f:raise GuestError("Unsupported F3 prefix")
            return
        if 0xb8<=op<=0xbf:
            self.setreg(op-0xb8+(8 if rex&1 else 0),w,self.fetch(w//8));return
        if 0x50<=op<=0x57:self.push(self.r[op-0x50+(8 if rex&1 else 0)]);return
        if 0x58<=op<=0x5f:self.r[op-0x58+(8 if rex&1 else 0)]=self.pop();return
        if op in (0x68,0x6a):self.push(signed(self.fetch(4 if op==0x68 else 1),32 if op==0x68 else 8)&MASK);return
        if op==0xc3:self.rip=self.pop();return
        if op==0xc2:
            n=self.fetch(2);self.rip=self.pop();self.r[4]+=n;return
        if op in (0xe8,0xe9,0xeb):
            delta=signed(self.fetch(1 if op==0xeb else 4),8 if op==0xeb else 32)
            target=(self.rip+delta)&MASK
            if op==0xe8:self.push(self.rip)
            self.rip=target;return
        if 0x70<=op<=0x7f:
            rel=signed(self.fetch(),8)
            if self.cond(op&15):self.rip=(self.rip+rel)&MASK
            return
        if op==0x0f:
            op2=self.fetch()
            if 0x80<=op2<=0x8f:
                rel=signed(self.fetch(4),32)
                if self.cond(op2&15):self.rip=(self.rip+rel)&MASK
                return
            if op2 in (0xb6,0xb7):
                r,o,_=self.modrm(rex);self.setreg(r,w,self.val(o,8 if op2==0xb6 else 16));return
            if op2==0x1f:self.modrm(rex);return
            raise GuestError("Unsupported 0F opcode 0x%x"%op2)
        if op in (0x89,0x8b,0x8d,0xc7,0xc6,0x88,0x8a,0xff):
            r,o,ext=self.modrm(rex)
            if op==0x89:self.assign(o,w,self.reg(r,w))
            elif op==0x8b:self.setreg(r,w,self.val(o,w))
            elif op==0x8d:self.setreg(r,w,self.addr(o))
            elif op in (0x88,0x8a):
                if not rex and (4<=r<8 or (o[0]=="reg" and 4<=o[1]<8)):raise GuestError("Legacy high-byte register not implemented")
                if op==0x88:self.assign(o,8,self.reg(r,8))
                else:self.setreg(r,8,self.val(o,8))
            elif op in (0xc7,0xc6):
                if ext!=0:raise GuestError("Unsupported MOV group")
                bits=8 if op==0xc6 else min(w,32);v=self.fetch(bits//8)
                if w==64 and op==0xc7:v=signed(v,32)
                self.assign(o,8 if op==0xc6 else w,v)
            elif ext in (2,4,6):
                v=self.val(o,64)
                if ext==6:self.push(v)
                else:
                    if ext==2:self.push(self.rip)
                    self.rip=v
            else:raise GuestError("Unsupported FF group")
            return
        pairs={0x01:("add",False),0x03:("add",True),0x29:("sub",False),0x2b:("sub",True),0x31:("xor",False),0x33:("xor",True),0x21:("and",False),0x23:("and",True),0x09:("or",False),0x0b:("or",True),0x39:("sub",False),0x3b:("sub",True),0x85:("and",False)}
        if op in pairs:
            kind,rev=pairs[op];r,o,_=self.modrm(rex);left,right=(self.reg(r,w),self.val(o,w)) if rev else (self.val(o,w),self.reg(r,w));v=self.flags(w,left,right,kind)
            if op not in (0x39,0x3b,0x85):
                if rev:self.setreg(r,w,v)
                else:self.assign(o,w,v)
            return
        if op in (0x81,0x83):
            _,o,ext=self.modrm(rex);bits=8 if op==0x83 else min(w,32);imm=signed(self.fetch(bits//8),bits)
            kinds={0:"add",1:"or",4:"and",5:"sub",6:"xor",7:"sub"}
            if ext not in kinds:raise GuestError("Unsupported arithmetic group")
            v=self.flags(w,self.val(o,w),imm,kinds[ext])
            if ext!=7:self.assign(o,w,v)
            return
        raise GuestError("Unsupported x64 opcode 0x%02x at RVA 0x%x"%(op,start-self.pe.base))
    def run(self):
        warnings=self.pe.warnings()
        if any(not x.startswith("Unsupported imports:") for x in warnings):raise GuestError("; ".join(warnings))
        while not self.ended:
            if self.steps>=self.limit or time.monotonic()>self.deadline:raise GuestError("Execution limit reached")
            self.steps+=1;self.step()
        return self.code,"".join(self.output),self.steps
def describe(pe):
    out=["Windows PE32+ · x86-64",f"Image size: {len(pe.image)} bytes",f"Entry RVA: 0x{pe.entry:x}",f"Imported functions: {len(pe.imports)}"]
    out.extend(pe.warnings() or ["No unsupported features detected in the header; runtime compatibility is not guaranteed."])
    return "\n".join(out)
