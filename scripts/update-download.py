#!/usr/bin/env python3
import base64,json,os,re,subprocess
from pathlib import Path
repo=os.environ["GITHUB_REPOSITORY"];run=os.environ["GITHUB_RUN_ID"];sha=os.environ["GITHUB_SHA"]
version=Path("packaging/VERSION").read_text().strip()
def gh(path):return json.loads(subprocess.check_output(["gh","api",path]))
if gh("repos/"+repo+"/git/ref/heads/main")["object"]["sha"]!=sha:
    print("Newer commit exists; not overwriting the download page");raise SystemExit(0)
a=next(x for x in gh("repos/"+repo+"/actions/runs/"+run+"/artifacts")["artifacts"] if x["name"]=="Curto-Liquid-amd64" and not x["expired"])
release=gh("repos/"+repo+"/releases/tags/liquid-"+version)
assert not release["draft"] and not release["prerelease"]
url=release["html_url"];zipurl="https://github.com/"+repo+"/actions/runs/"+run+"/artifacts/"+str(a["id"])
r=gh("repos/"+repo+"/contents/README.md")
s=base64.b64decode(r["content"]).decode()
s=re.sub(r"^# Curto OS Liquid.*$", "# Curto OS Liquid "+version,s,count=1,flags=re.M)
s=re.sub(r"<!-- DOWNLOADS:START -->[\s\S]*?<!-- DOWNLOADS:END -->",lambda m:("<!-- DOWNLOADS:START -->\n"
    "> **Важно:** для скачивания необходимо [войти в GitHub](https://github.com/login).\n"
    ">\n> **Important:** you must [sign in to GitHub](https://github.com/login) before downloading.\n\n"
    "[![Скачать Curto OS Liquid "+version+"](https://img.shields.io/badge/DOWNLOAD%20CURTO%20OS-"+f'{a["size_in_bytes"]/1e9:.2f}'+"%20GB-1677D2?style=for-the-badge)]("+zipurl+")\n\n"
    "**Curto Liquid "+version+" · ISO в ZIP / ISO inside ZIP.** Доступен до / available until "+a["expires_at"][:10]+". Распакуйте ZIP и проверьте SHA256SUMS.\n"
    "<!-- DOWNLOADS:END -->"),s,count=1)
body=json.dumps({"message":"Update download page to Curto "+version+" [skip ci]","sha":r["sha"],"content":base64.b64encode(s.encode()).decode(),"branch":"main"})
subprocess.run(["gh","api","--method","PUT","repos/"+repo+"/contents/README.md","--input","-"],input=body,text=True,check=True)
