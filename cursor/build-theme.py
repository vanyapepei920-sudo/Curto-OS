#!/usr/bin/env python3
"""Original Curto Liquid Xcursor artwork, rendered at native cursor sizes."""
import math,os,sys,subprocess,tempfile,pathlib,struct,ctypes
from PIL import Image
out=pathlib.Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
target=out/"cursors";target.mkdir(exist_ok=True)
(out/"index.theme").write_text("[Icon Theme]\nName=Curto Liquid\nComment=Original frosted cyan Curto cursor theme\nInherits=breeze_cursors,Adwaita\n")
SIZES=(24,32,48,64)
IMAGE_TYPE=0xfffd0002
def write_xcursor(path,frames):
    # Xcursor image chunks use little-endian ARGB32 with premultiplied alpha.
    chunks=[]
    for size,hx,hy,png,delay in frames:
        im=Image.open(png).convert("RGBA");w,h=im.size
        pixels=bytearray()
        for r,g,b,a in im.getdata():
            pixels.extend(((b*a+127)//255,(g*a+127)//255,(r*a+127)//255,a))
        chunks.append((size,struct.pack("<9I",36,IMAGE_TYPE,size,1,w,h,hx,hy,delay)+pixels))
    offset=16+12*len(chunks)
    with path.open("wb") as stream:
        stream.write(struct.pack("<4sIII",b"Xcur",16,0x10000,len(chunks)))
        for size,chunk in chunks:
            stream.write(struct.pack("<3I",IMAGE_TYPE,size,offset));offset+=len(chunk)
        for _,chunk in chunks:stream.write(chunk)

gradient='<defs><linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f8ffff"/><stop offset=".52" stop-color="#b6efff"/><stop offset="1" stop-color="#50bad8"/></linearGradient></defs>'
def path(d,fill="url(#glass)",stroke="#10243a",width=1.5):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'
def outline(d,fill="url(#glass)"):
    return path(d,fill,"#0a1c30",2.5)+path(d,fill,"#6deaff",.8)
def line(d):
    return path(d,"none","#0b2035",3.9)+path(d,"none","#c1f5ff",1.9)
def circle(x,y,r,fill="#b6f5ff",stroke="#142c45",width=1.3):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'
def svg(body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'+gradient+body+'</svg>'
def arrow():
    return outline("M4 2.8 L4 25.8 L10.4 19.8 L15.6 29 L19.7 26.8 L14.7 17.8 L24 17.8 Z")+path("M6 6.2 L6 21.3 L10.5 16.9","none","#ffffff",.8)
def spinner(phase,cx=16,cy=16,r=9.6):
    chunks=[]
    for i in range(12):
        a=((i+phase)%12)*math.tau/12
        opacity=.24+.76*(i+1)/12
        x1=cx+math.sin(a)*r*.69;y1=cy+math.cos(a)*r*.69
        x2=cx+math.sin(a)*r;y2=cy+math.cos(a)*r
        chunks.append(f'<path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke="#0a2033" stroke-width="3.3" stroke-linecap="round"/><path d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}" stroke="#83e9ff" opacity="{opacity:.2f}" stroke-width="1.8" stroke-linecap="round"/>')
    return "".join(chunks)
def rotate(body,angle):return f'<g transform="rotate({angle} 16 16)">{body}</g>'
def badge(text,body=None):
    return (arrow() if body is None else body)+circle(24,23,6,"#173c56","#94ecff",1.1)+f'<text x="24" y="26" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-size="9" font-weight="bold" fill="#ecfdff">{text}</text>'
hand=outline("M10 15 L10 5 Q10 2.5 12.5 2.5 Q15 2.5 15 5 L15 12 Q18 9 20 12.5 Q23 10.5 25 14 Q28 13 29 16 L28 22 Q27 28 23 30 L13 30 Q11 25 7 21 Q4 18 5 16 Q7 14 10 17 Z")
grab=outline("M6 16 L6 9 Q8 6 10 9 L11 15 L11 5 Q13 2 15 5 L15 13 L16 4 Q18 2 20 5 L20 13 L22 6 Q25 4 26 8 L25 16 L28 13 Q31 13 29 18 L26 25 Q24 29 20 30 L12 30 Q8 27 7 22 Z")
closed=outline("M7 16 L7 10 Q7 7 11 8 L12 5 Q15 4 17 7 Q21 4 23 8 Q27 7 28 12 L28 21 Q26 28 21 29 L13 29 Q7 26 7 16 Z")+path("M12 9v8m5-9v8m6-7v8","none","#326d86",1.1)
resize=outline("M3 16 L10 9 L10 13.5 L22 13.5 L22 9 L29 16 L22 23 L22 18.5 L10 18.5 L10 23 Z")
move=outline("M16 2 L22 8 L18.5 8 L18.5 13.5 L24 13.5 L24 10 L30 16 L24 22 L24 18.5 L18.5 18.5 L18.5 24 L22 24 L16 30 L10 24 L13.5 24 L13.5 18.5 L8 18.5 L8 22 L2 16 L8 10 L8 13.5 L13.5 13.5 L13.5 8 L10 8 Z")
cross=line("M16 3V11 M16 21V29 M3 16H11 M21 16H29")+circle(16,16,2,"#a3edf9","#17344c",1)
text=line("M10 3H22 M16 3V29 M10 29H22")
forbidden=circle(16,16,11,"#133044","#97ecff",2)+line("M8.5 23.5L23.5 8.5")
mag=outline("M20 20L28 28L25 31L17 23 Z")+circle(13,13,9,"#193a57","#a9f6ff",2)
shapes={
 "left_ptr":([arrow()],(4,3)),
 "right_ptr":(['<g transform="translate(32 0) scale(-1 1)">'+arrow()+"</g>"],(28,3)),
 "hand2":([hand],(12,3)),
 "xterm":([text],(16,16)),
 "vertical-text":([rotate(text,90)],(16,16)),
 "crosshair":([cross],(16,16)),
 "fleur":([move],(16,16)),
 "sb_h_double_arrow":([resize],(16,16)),
 "sb_v_double_arrow":([rotate(resize,90)],(16,16)),
 "size_fdiag":([rotate(resize,45)],(16,16)),
 "size_bdiag":([rotate(resize,-45)],(16,16)),
 "not-allowed":([forbidden],(16,16)),
 "watch":([spinner(i) for i in range(12)],(16,16)),
 "left_ptr_watch":([arrow()+spinner(i,24,24,5.8) for i in range(12)],(4,3)),
 "question_arrow":([badge("?")],(4,3)),
 "context-menu":([badge("≡")],(4,3)),
 "openhand":([grab],(16,16)),
 "closedhand":([closed],(16,16)),
 "dnd-copy":([badge("+")],(4,3)),
 "dnd-link":([badge("↗")],(4,3)),
 "dnd-none":([badge("×")],(4,3)),
 "zoom-in":([mag+line("M9 13H17 M13 9V17")],(13,13)),
 "zoom-out":([mag+line("M9 13H17")],(13,13)),
}
aliases={
 "left_ptr":"default arrow top_left_arrow left-arrow",
 "right_ptr":"right-arrow",
 "hand2":"pointer hand hand1 link",
 "xterm":"text ibeam beam",
 "vertical-text":"vertical_text",
 "crosshair":"cross tcross cell plus",
 "fleur":"move all-scroll size_all dnd-move",
 "sb_h_double_arrow":"ew-resize col-resize size_hor h_double_arrow left_side right_side e-resize w-resize",
 "sb_v_double_arrow":"ns-resize row-resize size_ver v_double_arrow top_side bottom_side n-resize s-resize",
 "size_fdiag":"nwse-resize nw-resize se-resize top_left_corner bottom_right_corner",
 "size_bdiag":"nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner",
 "not-allowed":"forbidden crossed_circle no-drop no_drop",
 "watch":"wait busy",
 "left_ptr_watch":"progress half-busy half_busy",
 "question_arrow":"help whats_this",
 "context-menu":"context_menu",
 "openhand":"grab open_hand",
 "closedhand":"grabbing closed_hand",
 "dnd-copy":"copy drag-copy",
 "dnd-link":"alias drag-link",
 "dnd-none":"drag-no-drop",
}
# Xcursor legacy hashes used by Qt/X11 and browsers.
aliases["hand2"]+=" 9d800788f1b08800ae810202380a0822"
aliases["left_ptr_watch"]+=" 08e8e1c95fe2fc01f976f1e063a24ccd"
aliases["sb_h_double_arrow"]+=" 028006030e0e7ebffc7f7070c0600140"
aliases["sb_v_double_arrow"]+=" 00008160000006810000408080010102"
aliases["fleur"]+=" 4498f0e0c1937ffe01fd06f973665830"
with tempfile.TemporaryDirectory() as tmp:
    work=pathlib.Path(tmp)
    for name,(frames,hot) in shapes.items():
        lines=[]
        for size in SIZES:
            hx=round(hot[0]*size/32);hy=round(hot[1]*size/32)
            for i,body in enumerate(frames):
                src=work/f"{name}-{size}-{i}.svg";png=src.with_suffix(".png")
                src.write_text(svg(body),encoding="utf-8")
                subprocess.run(["rsvg-convert","-w",str(size),"-h",str(size),"-o",str(png),str(src)],check=True)
                lines.append((size,hx,hy,png,80 if len(frames)>1 else 0))
        write_xcursor(target/name,lines)
        for alias in aliases.get(name,"").split():
            (target/alias).symlink_to(name)
    src=work/"preview.svg";src.write_text(svg(arrow()))
    subprocess.run(["rsvg-convert","-w","128","-h","128","-o",str(out/"preview.png"),str(src)],check=True)
# Validate binary Xcursor headers and four sizes for each original state.
for name,(frames,_) in shapes.items():
    data=(target/name).read_bytes()
    magic,header,version,n=struct.unpack_from("<4sIII",data)
    assert magic==b"Xcur" and n==len(SIZES)*len(frames),(name,n)
    sizes={struct.unpack_from("<III",data,header+12*i)[1] for i in range(n)}
    assert sizes==set(SIZES),(name,sizes)
lib=ctypes.CDLL("libXcursor.so.1")
lib.XcursorFilenameLoadImages.argtypes=[ctypes.c_char_p,ctypes.c_int]
lib.XcursorFilenameLoadImages.restype=ctypes.c_void_p
lib.XcursorImagesDestroy.argtypes=[ctypes.c_void_p]
for name in shapes:
    for size in SIZES:
        images=lib.XcursorFilenameLoadImages(os.fsencode(target/name),size)
        assert images,(name,size)
        lib.XcursorImagesDestroy(images)
print("CURTO_CURSOR_THEME_OK",len(shapes),"states")
