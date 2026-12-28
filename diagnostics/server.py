#!/usr/bin/python3
"""Read-only local health portal. Root repair is never served over HTTP."""
import html,os,shutil,socket,subprocess,threading,sys,time,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
def command(args,timeout=4):
    try:
        p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=timeout,env={"PATH":"/usr/bin:/bin","LANG":"C"})
        return p.returncode,p.stdout[:4096].strip()
    except (OSError,subprocess.TimeoutExpired):return -1,""
def health():
    disk=shutil.disk_usage("/")
    mem={}
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                k,_,v=line.partition(":")
                if k in ("MemTotal","MemAvailable"):mem[k]=int(v.strip().split()[0])
    except (OSError,ValueError):pass
    total=mem.get("MemTotal",0);avail=mem.get("MemAvailable",0)
    rc,audit=command(["dpkg","--audit"])
    svc={}
    for s in ("NetworkManager","dbus","curto-diagnostics"):
        code,state=command(["systemctl","is-active",s+".service"])
        svc[s]=state if state in ("active","inactive","failed","activating","deactivating","reloading") else "unknown"
    try: version=open("/usr/share/curto-center/version").read().strip()[:40]
    except OSError:version="unknown"
    return {"version":version,"disk_used":round(100*disk.used/disk.total),"disk_free":round(disk.free/1024**3,1),"ram_used":round(100*(total-avail)/total) if total else None,"load":round(os.getloadavg()[0],2),"package_status":"ok" if rc==0 and not audit else "check" if rc==0 else "unknown","audit":audit if rc==0 else "Проверка недоступна","services":svc,"interface_count":len([n for _,n in socket.if_nameindex() if n!="lo"])}
def render(d):
    esc=lambda v:html.escape(str(v),quote=True)
    mem=d["ram_used"] if d["ram_used"] is not None else "—"
    state={"ok":"Пакетная база в порядке","check":"Нужна проверка пакетов","unknown":"Статус пакетов недоступен"}[d["package_status"]]
    services="".join(f'<div class="line"><span>{esc(k)}</span><strong>{esc(v)}</strong></div>' for k,v in d["services"].items())
    audit=esc(d["audit"] or "Незавершённых операций dpkg не обнаружено.")
    return """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Curto Recovery</title><style>
    *{box-sizing:border-box}body{margin:0;color:#e8f4ff;background:radial-gradient(ellipse at 75% 0%,#203f63,#0a1221 58%);font:16px system-ui,sans-serif;min-height:100vh}main{max-width:1080px;margin:auto;padding:36px 22px 60px}header{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:32px}h1{font-size:clamp(28px,5vw,47px);letter-spacing:-.04em;margin:4px 0 8px}h2{font-size:20px;margin:0 0 18px}.brand{font-weight:750;color:#8ce5f8;letter-spacing:.02em}.muted{color:#a7bfd9;line-height:1.55}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin:18px 0}.card{background:linear-gradient(142deg,#263a54d9,#152238df);border:1px solid #45617c;border-radius:22px;padding:22px;box-shadow:0 14px 36px #0003}.metric{font-size:38px;font-weight:650;letter-spacing:-.04em;margin:7px 0}.track{height:8px;background:#0d192b;border-radius:10px;overflow:hidden}.track span{display:block;height:100%;background:#79dfe9;border-radius:10px}a.button{display:inline-block;padding:12px 19px;border-radius:12px;background:#8be3ef;color:#081d2b;font-weight:700;text-decoration:none}a.secondary{background:#263e58;color:#e6f4ff;border:1px solid #4f7390}.line{display:flex;justify-content:space-between;border-top:1px solid #40556c;padding:11px 0;gap:12px}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:220px;overflow:auto;background:#0c182b;padding:15px;border-radius:12px;color:#c5d8e9}footer{margin-top:24px;color:#9eb3cb;font-size:13px}</style></head>
    <body><main><header><div><div class="brand">CURTO RECOVERY</div><h1>Диагностика системы</h1><div class="muted">Curto OS """+esc(d["version"])+""" · Локальная панель</div></div><a class="button secondary" href="/">Обновить</a></header>
    <div class="grid"><section class="card"><div class="muted">Системный диск</div><div class="metric">"""+esc(d["disk_used"])+"""%</div><div class="track"><span style="width:"""+esc(d["disk_used"])+"""%"></span></div><p class="muted">Свободно """+esc(d["disk_free"])+""" ГБ</p></section>
    <section class="card"><div class="muted">Оперативная память</div><div class="metric">"""+esc(mem)+"""%</div><div class="track"><span style="width:"""+esc(d["ram_used"] or 0)+"""%"></span></div></section>
    <section class="card"><div class="muted">Нагрузка CPU (1 мин)</div><div class="metric">"""+esc(d["load"])+"""</div><p class="muted">Сетевых интерфейсов: """+esc(d["interface_count"])+"""</p></section></div>
    <div class="grid"><section class="card"><h2>Службы системы</h2>"""+services+"""</section><section class="card"><h2>Восстановление</h2><p class="muted">Исправление пакетов, восстановление приложений и перезапуск сети. Изменения подтверждаются в отдельном приложении локальным администратором.</p><a class="button" href="curto-repair://open">Открыть восстановление</a><p class="muted">Если браузер не запускает приложение, откройте Curto Recovery в меню системы.</p></section></div>
    <section class="card"><h2>"""+esc(state)+"""</h2><pre>"""+audit+"""</pre></section><footer>Доступ только с этого компьютера. Веб-панель не выполняет административные команды.</footer></main></body></html>"""
class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup();self.connection.settimeout(8)
    def log_message(self,*args):pass
    def headers_ok(self):
        port=self.server.server_port
        allowed={f"localhost:{port}",f"127.0.0.1:{port}",f"[::1]:{port}"}
        return self.headers.get("Host","").lower() in allowed and self.headers.get("Origin","") in {"",*(f"http://{h}" for h in allowed)}
    def respond(self,status,body,kind="text/plain; charset=utf-8"):
        payload=body.encode()
        self.send_response(status);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(payload)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header("Referrer-Policy","no-referrer");self.end_headers();self.wfile.write(payload)
    def do_GET(self):
        if not self.headers_ok():return self.respond(403,"Forbidden")
        if self.path=="/":return self.respond(200,render(health()),"text/html; charset=utf-8")
        if self.path=="/health":return self.respond(200,"OK")
        return self.respond(404,"Not found")
    def do_POST(self):self.respond(405,"Read-only portal")
    do_PUT=do_DELETE=do_PATCH=do_POST
class IPv6Server(ThreadingHTTPServer):
    address_family=socket.AF_INET6
    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6,socket.IPV6_V6ONLY,1)
        super().server_bind()
def selftest():
    s=ThreadingHTTPServer(("127.0.0.1",0),Handler)
    threading.Thread(target=s.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{s.server_port}"
    try:
        with urlopen(url+"/health",timeout=10) as r:assert r.read()==b"OK"
        with urlopen(url+"/",timeout=25) as r:assert "Curto Recovery" in r.read().decode()
        for req,code in ((Request(url+"/",headers={"Host":"external.invalid"}),403),(Request(url+"/",data=b"action=repair"),405)):
            try:urlopen(req,timeout=10)
            except HTTPError as e:assert e.code==code
            else:raise AssertionError("Unexpected response")
    finally:s.shutdown();s.server_close()
    print("CURTO_DIAGNOSTICS_HTTP_OK")
if __name__=="__main__":
    if "--self-test" in sys.argv:selftest()
    else:
        server=ThreadingHTTPServer(("127.0.0.1",7192),Handler)
        try:
            v6=IPv6Server(("::1",7192),Handler);threading.Thread(target=v6.serve_forever,daemon=True).start()
        except OSError:pass
        server.serve_forever()
