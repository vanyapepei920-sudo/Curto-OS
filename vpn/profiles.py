"""Import common standard proxy links; never execute imported configuration."""
import base64, json, re, urllib.parse, uuid, ipaddress
from pathlib import Path
from urllib.request import Request, urlopen
MAX=2*1024*1024
PROTOCOLS={"vless","vmess","trojan","shadowsocks","socks"}
class ProfileError(ValueError): pass
def b64(s):
    s=s.strip().replace("-","+").replace("_","/")
    return base64.b64decode(s+"="*((-len(s))%4),validate=True).decode("utf-8")
def endpoint(host,port):
    if not host or len(host)>253 or not re.fullmatch(r"[a-zA-Z0-9._:%-]+",host): raise ProfileError("Некорректный адрес сервера")
    p=int(port)
    if not 1<=p<=65535: raise ProfileError("Некорректный порт")
    return host,p
def label(s,default):
    return "".join(c for c in str(s or default) if c.isprintable())[:100]
def stream(q,host):
    net=q.get("type","tcp").lower()
    net={"raw":"tcp"}.get(net,net)
    if net not in {"tcp","ws","grpc","httpupgrade","xhttp"}: raise ProfileError("Этот транспорт пока не поддерживается")
    security=q.get("security","none").lower()
    if security not in {"none","tls","reality"}: raise ProfileError("Неизвестный тип защиты")
    s={"network":net,"security":security}
    if net=="ws": s["wsSettings"]={"path":q.get("path","/"),"headers":{"Host":q.get("host",host)}}
    if net=="grpc": s["grpcSettings"]={"serviceName":q.get("serviceName",q.get("path","")).lstrip("/"),"multiMode":q.get("mode")=="multi"}
    if net=="httpupgrade": s["httpupgradeSettings"]={"path":q.get("path","/"),"host":q.get("host",host)}
    if net=="xhttp": s["xhttpSettings"]={"path":q.get("path","/"),"host":q.get("host",host),"mode":q.get("mode","auto")}
    if net=="tcp" and q.get("headerType","none")!="none": raise ProfileError("TCP-заголовки этого типа требуют JSON")
    if security=="tls":
        s["tlsSettings"]={"serverName":q.get("sni") or q.get("peer") or host,"allowInsecure":False}
        if q.get("fp"): s["tlsSettings"]["fingerprint"]=q["fp"]
        if q.get("alpn"): s["tlsSettings"]["alpn"]=q["alpn"].split(",")
    if security=="reality":
        if not q.get("pbk"): raise ProfileError("Для REALITY нужен публичный ключ")
        s["realitySettings"]={"serverName":q.get("sni") or host,"fingerprint":q.get("fp","chrome"),"password":q["pbk"],"shortId":q.get("sid",""),"spiderX":q.get("spx","")}
    return s
def profile(name,out):
    if out.get("protocol") not in PROTOCOLS: raise ProfileError("Неподдерживаемый протокол")
    out=dict(out)
    out.pop("proxySettings",None)
    out.pop("tag",None)
    out["tag"]="remote"
    return {"name":label(name,out["protocol"].upper()),"kind":"xray","outbound":out}
def parse_link(raw):
    if raw.lower().startswith("happ://"): raise ProfileError("Закрытая подписка Happ: запросите обычную ссылку или открытый профиль")
    if raw.startswith("vmess://"):
        d=json.loads(b64(raw[8:]))
        host,port=endpoint(d["add"],d["port"]); ident=str(uuid.UUID(d["id"]))
        q={"type":d.get("net","tcp"),"security":d.get("tls") or "none","sni":d.get("sni") or d.get("host") or host,"host":d.get("host") or host,"path":d.get("path") or "/","headerType":d.get("type","none")}
        if d.get("fp"):q["fp"]=d["fp"]
        user={"id":ident,"alterId":int(d.get("aid",0)),"security":d.get("scy","auto")}
        return profile(d.get("ps"),{"protocol":"vmess","settings":{"vnext":[{"address":host,"port":port,"users":[user]}]},"streamSettings":stream(q,host)})
    p=urllib.parse.urlsplit(raw)
    q={k:v[-1] for k,v in urllib.parse.parse_qs(p.query,keep_blank_values=True).items()}
    name=urllib.parse.unquote(p.fragment)
    scheme=p.scheme.lower()
    if scheme=="ss":
        body=raw[5:].split("#",1)[0].split("?",1)[0].rstrip("/")
        if q.get("plugin"): raise ProfileError("Плагин Shadowsocks не поддерживается")
        if "@" not in body: body=b64(body)
        auth,addr=body.rsplit("@",1)
        if ":" not in auth:auth=b64(urllib.parse.unquote(auth))
        method,pw=auth.split(":",1)
        pp=urllib.parse.urlsplit("ss://"+addr);host,port=endpoint(pp.hostname,pp.port)
        return profile(name,{"protocol":"shadowsocks","settings":{"servers":[{"address":host,"port":port,"method":method,"password":urllib.parse.unquote(pw)}]}})
    host,port=endpoint(p.hostname,p.port);user=urllib.parse.unquote(p.username or "");pw=urllib.parse.unquote(p.password or "")
    if scheme=="vless":
        u={"id":str(uuid.UUID(user)),"encryption":q.get("encryption","none")}
        if q.get("flow"):u["flow"]=q["flow"]
        out={"protocol":"vless","settings":{"vnext":[{"address":host,"port":port,"users":[u]}]},"streamSettings":stream(q,host)}
    elif scheme=="trojan":
        if not user:raise ProfileError("Не указан пароль Trojan")
        q.setdefault("security","tls")
        out={"protocol":"trojan","settings":{"servers":[{"address":host,"port":port,"password":user}]},"streamSettings":stream(q,host)}
    elif scheme in {"socks","socks5"}:
        server={"address":host,"port":port}
        if user:server["users"]=[{"user":user,"pass":pw}]
        out={"protocol":"socks","settings":{"servers":[server]}}
    else: raise ProfileError("Неподдерживаемый формат ссылки")
    return profile(name or host,out)
def parse_text(text):
    text=text.strip()
    if len(text)>MAX:raise ProfileError("Слишком большой профиль")
    if text.startswith("{") or text.startswith("["):
        data=json.loads(text)
        if isinstance(data,dict): data=data.get("outbounds",[data])
        if not isinstance(data,list):raise ProfileError("Некорректный JSON")
        out=[profile(x.get("tag") or x.get("protocol"),x) for x in data if isinstance(x,dict) and x.get("protocol") in PROTOCOLS]
        if not out:raise ProfileError("В JSON нет поддерживаемых исходящих подключений")
        return out
    if "://" not in text: text=b64("".join(text.split()))
    result=[]
    for line in text.splitlines():
        if line.strip() and not line.startswith("#"):
            result.append(parse_link(line.strip()))
        if len(result)>500:raise ProfileError("Слишком много профилей")
    if not result:raise ProfileError("Нет профилей")
    return result
def fetch_subscription(url):
    p=urllib.parse.urlsplit(url)
    if p.scheme!="https" or not p.hostname or p.username or p.password: raise ProfileError("Подписка должна быть HTTPS-ссылкой")
    with urlopen(Request(url,headers={"User-Agent":"CurtoVPN/0.8"}),timeout=15) as res:
        if urllib.parse.urlsplit(res.geturl()).scheme!="https":raise ProfileError("Небезопасное перенаправление")
        data=res.read(MAX+1)
    if len(data)>MAX:raise ProfileError("Подписка слишком большая")
    return parse_text(data.decode("utf-8-sig"))
def configuration(p,socks=10808,http=10809):
    return {"log":{"loglevel":"warning"},"inbounds":[{"listen":"127.0.0.1","port":socks,"protocol":"socks","settings":{"auth":"noauth","udp":True}},{"listen":"127.0.0.1","port":http,"protocol":"http","settings":{}}],"outbounds":[p["outbound"]]}
