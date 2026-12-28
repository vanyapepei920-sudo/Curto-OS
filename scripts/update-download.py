#!/usr/bin/env python3
import base64,json,os,re,subprocess
repo=os.environ["GITHUB_REPOSITORY"]
run=os.environ["GITHUB_RUN_ID"]
sha=os.environ["GITHUB_SHA"]
def gh(path):
    return json.loads(subprocess.check_output(["gh","api",path]))
head=gh("repos/"+repo+"/git/ref/heads/main")["object"]["sha"]
if head!=sha:
    print("Newer commit exists; not overwriting its download button");raise SystemExit(0)
items=gh("repos/"+repo+"/actions/runs/"+run+"/artifacts")["artifacts"]
a=next(x for x in items if x["name"]=="Curto-Liquid-amd64" and not x["expired"])
size=f'{a["size_in_bytes"]/1e9:.2f}'
link="https://github.com/"+repo+"/actions/runs/"+run+"/artifacts/"+str(a["id"])
r=gh("repos/"+repo+"/contents/README.md")
s=base64.b64decode(r["content"]).decode()
s=re.sub(r"^# Curto OS Liquid.*$", "# Curto OS Liquid — 0.9.1 Preview",s,count=1,flags=re.M)
button=f"[![Скачать Curto OS Liquid 0.9.1 — ISO в ZIP, {size} GB](https://img.shields.io/badge/DOWNLOAD%20CURTO%20OS-{size}%20GB-1677D2?style=for-the-badge)]({link})"
s=re.sub(r"^\[!\[Скачать Curto OS Liquid[^\n]+$",lambda m:button,s,count=1,flags=re.M)
s=re.sub(r"^\*\*Curto Liquid[^\n]+$",lambda m:"**Curto Liquid 0.9.1 · ISO для x86-64 в ZIP-архиве.** Архив доступен до "+a["expires_at"][:10]+". После скачивания распакуйте ZIP и проверьте SHA256SUMS.",s,count=1,flags=re.M)
s=s.replace("The current download still points to the previous verified ISO until the new build passes.\\n\\n","").replace("## Curto Recovery choice — 0.9.1 (next build)","## Curto Recovery choice — 0.9.1").replace("The current download still points to 0.5.0 until the new ISO passes the build and boot checks.\n\n","").replace("The current download still points to 0.4.0 until the new ISO passes the build and boot checks.\n\n","").replace("The current download still points to 0.3.0 until the new ISO passes the build and boot checks.\n\n","").replace("The current download still points to 0.2.2 until the new ISO passes the build and boot checks.\n\n","").replace("The download button above currently points to 0.1 until the new build succeeds. ","")
body=json.dumps({"message":"Update download button to Curto 0.9.1 ISO [skip ci]","sha":r["sha"],"content":base64.b64encode(s.encode()).decode(),"branch":"main"})
subprocess.run(["gh","api","--method","PUT","repos/"+repo+"/contents/README.md","--input","-"],input=body,text=True,check=True)
