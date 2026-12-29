"""Remove only public Curto ISO downloads, keeping release metadata and packages."""
import json,os,re,subprocess
from pathlib import Path
repo=os.environ["GITHUB_REPOSITORY"]
prefix="repos/"+repo
def api(path):
    return json.loads(subprocess.check_output(["gh","api",path]))
def paginated(path):
    return [int(x) for x in subprocess.check_output(["gh","api","--paginate",path,"--jq",".[].id"],text=True).splitlines()]
def is_iso(name):
    return bool(re.fullmatch(r"Curto[-_.].*\.iso(?:\.(?:part\d+|zip))?",name,re.I)) or name in {"Curto-Liquid-amd64.zip","Curto-Liquid-amd64-ISO.zip"}
for ident in paginated(prefix+"/releases?per_page=100"):
    release=api(prefix+"/releases/"+str(ident))
    assets=api(prefix+"/releases/"+str(ident)+"/assets?per_page=100")
    removed=[]
    for a in assets:
        if is_iso(a["name"]) or a["name"] in {"PARTS.sha256","assemble-iso.py"}:
            subprocess.run(["gh","api","--method","DELETE",prefix+"/releases/assets/"+str(a["id"])],check=True)
            removed.append(a["name"])
    if removed or release["tag_name"]=="liquid-1.0.0":
        if release["tag_name"]=="liquid-1.0.0":
            body=Path("RELEASE-NOTES.md").read_text()+"\n[Download ISO ZIP (GitHub sign-in required)](https://github.com/vanyapepei920-sudo/Curto-OS/actions/runs/52488250764/artifacts/18131088303)\n"
        else:
            body="**ISO downloads now require GitHub sign-in.** See the [current download button](https://github.com/"+repo+"#readme). Public ISO files were removed.\n\n"+(release.get("body") or "")
        subprocess.run(["gh","api","--method","PATCH",prefix+"/releases/"+str(ident),"--input","-"],input=json.dumps({"body":body}),text=True,check=True)
    still=[a["name"] for a in api(prefix+"/releases/"+str(ident)+"/assets?per_page=100") if is_iso(a["name"])]
    if still:raise RuntimeError("Public ISO assets remain: "+str(still))
    print(release["tag_name"],"removed:",", ".join(removed) or "none")
print("CURTO_PUBLIC_ISO_REMOVAL_OK")
