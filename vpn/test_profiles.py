import base64,json,os,sys,subprocess,tempfile,socket,threading,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from profiles import parse_text,configuration,ProfileError
ident="11111111-2222-4333-8444-555555555555"
b64=lambda s:base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")
links=[
 "vless://"+ident+"@example.com:443?security=tls&type=ws&path=%2Ftest#VLESS",
 "vmess://"+b64(json.dumps({"add":"example.com","port":"443","id":ident,"net":"tcp","aid":"0","ps":"VMess"})),
 "trojan://fake-password@example.com:443?security=tls#Trojan",
 "ss://"+b64("aes-256-gcm:fake-password")+"@example.com:443#Shadowsocks",
 "socks://fake:password@example.com:1080#SOCKS",
 "vless://"+ident+"@example.com:443?security=reality&sni=example.com&pbk="+b64("01234567890123456789012345678901")+"&sid=0123&fp=chrome#REALITY",
]
profiles=parse_text("\n".join(links))
assert len(profiles)==6
assert len(parse_text(b64("\n".join(links))))==6
assert profiles[0]["outbound"]["streamSettings"]["wsSettings"]["path"]=="/test"
assert parse_text(json.dumps({"outbounds":[profiles[0]["outbound"]]}))[0]["outbound"]["protocol"]=="vless"
try:parse_text("happ://crypto/hidden")
except ProfileError:pass
else:raise AssertionError("Encrypted Happ link must be rejected")
if len(sys.argv)>1:
    core=str(Path(sys.argv[1]).resolve());env={**os.environ,"XRAY_LOCATION_ASSET":str(Path(core).parent)}
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/"test.json"
        for p in profiles:
            f.write_text(json.dumps(configuration(p)))
            subprocess.run([core,"run","-test","-config",str(f)],check=True,env=env)
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):self.send_response(200);self.end_headers();self.wfile.write(b"CURTO_PROXY_OK")
            def log_message(self,*a):pass
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        def port():
            with socket.socket() as s:s.bind(("127.0.0.1",0));return s.getsockname()[1]
        socks,http=port(),port()
        while http==socks:http=port()
        f.write_text(json.dumps(configuration({"outbound":{"protocol":"freedom","settings":{}}},socks,http)))
        proc=subprocess.Popen([core,"run","-config",str(f)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(50):
                try:
                    with socket.create_connection(("127.0.0.1",socks),.2):break
                except OSError:time.sleep(.1)
            for url in (f"socks5h://127.0.0.1:{socks}",f"http://127.0.0.1:{http}"):
                data=subprocess.check_output(["curl","-q","--noproxy","","--proxy",url,"--fail","--silent","--max-time","5",f"http://127.0.0.1:{server.server_port}"])
                assert data==b"CURTO_PROXY_OK"
        finally:
            proc.terminate();proc.wait(timeout=5);server.shutdown()
print("CURTO_VPN_TESTS_OK")
