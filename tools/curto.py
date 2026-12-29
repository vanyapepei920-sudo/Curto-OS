#!/usr/bin/python3
"""Curto OS's user-facing command suite. No embedded credentials or hidden services."""
import argparse,json,os,platform,re,shutil,subprocess,sys
from pathlib import Path
VERSION_FILE=Path("/usr/share/curto-center/version")
VERSION=VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "1.0.1"
PKG=re.compile(r"^[a-z0-9][a-z0-9+.-]*(?::[a-z0-9][a-z0-9-]*)?$")
PROFILES=("balanced","performance","power-saver")

def read(path,default=""):
 try:return Path(path).read_text(errors="replace").strip()
 except OSError:return default

def executable(name):
 return shutil.which(name) or ("/usr/games/"+name if os.access("/usr/games/"+name,os.X_OK) else None)
def call(args,check=False):
 try:return subprocess.run(args,check=check).returncode
 except (OSError,subprocess.SubprocessError) as e:
  print("curto:",e,file=sys.stderr);return 1
def capture(args,timeout=12):
 try:
  r=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
  return r.returncode,r.stdout.strip(),r.stderr.strip()
 except (OSError,subprocess.SubprocessError) as e:return 127,"",str(e)
def root_command(args):
 return call(args if os.geteuid()==0 else ["sudo",*args])
def gui(name,*args):
 if os.geteuid()==0:
  print("Open graphical applications from your regular desktop account.",file=sys.stderr);return 1
 try:subprocess.Popen([name,*args],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return 0
 except OSError as e:print(e,file=sys.stderr);return 1
def mib(n):return round(n/1048576,1)
def status_data():
 mem={}
 for line in read("/proc/meminfo").splitlines():
  m=re.match(r"^(\w+):\s+(\d+)",line)
  if m:mem[m.group(1)]=int(m.group(2))*1024
 total=mem.get("MemTotal",0);avail=mem.get("MemAvailable",0)
 disk=shutil.disk_usage("/")
 u=read("/proc/uptime","0").split()
 return {"curto_version":VERSION,"architecture":platform.machine(),"kernel":platform.release(),"cpu_threads":os.cpu_count() or 0,"memory_total_mib":mib(total),"memory_used_mib":mib(max(0,total-avail)),"disk_total_gib":round(disk.total/1073741824,2),"disk_free_gib":round(disk.free/1073741824,2),"uptime_seconds":int(float(u[0])) if u else 0}
def doctor():
 rows=[]
 def add(name,cmd,empty_ok=False):
  rc,out,err=capture(cmd)
  if rc==0:state="OK" if not (empty_ok and out) else "CHECK"
  else:state="CHECK"
  rows.append({"check":name,"state":state,"detail":(out or err or "No issues reported")[:3500]})
 add("Package database",["dpkg","--audit"],True)
 add("Failed system services",["systemctl","--failed","--no-pager","--no-legend"],True)
 add("NetworkManager",["nmcli","general","status"])
 add("Power profiles",["powerprofilesctl","get"])
 for name in ("gamemoderun","mangohud","pkcon","flatpak","curto-store","curto-center"):
  p=executable(name);rows.append({"check":name,"state":"OK" if p else "CHECK","detail":p or "Not installed"})
 d=shutil.disk_usage("/")
 rows.append({"check":"Free space","state":"OK" if d.free>2*1073741824 else "CHECK","detail":f"{d.free/1073741824:.1f} GiB free on /"})
 return rows
def parser():
 p=argparse.ArgumentParser(prog="curto",description="Curto OS tools / Системные команды Curto")
 p.add_argument("--version",action="version",version="Curto OS "+VERSION)
 sub=p.add_subparsers(dest="action")
 sub.add_parser("help",help="show command reference")
 sub.add_parser("version",help="show Curto version")
 a=sub.add_parser("status",aliases=["info"],help="system and resource info");a.add_argument("--json",action="store_true")
 a=sub.add_parser("doctor",help="local diagnostics");a.add_argument("--json",action="store_true")
 a=sub.add_parser("update",help="list cached updates, or update with --apply");a.add_argument("--apply",action="store_true")
 for key in ("install","remove"):
  a=sub.add_parser(key,help=key+" APT packages using normal administrator authentication");a.add_argument("packages",nargs="+")
 a=sub.add_parser("search",help="search the APT package cache");a.add_argument("query",nargs="+")
 a=sub.add_parser("profile",help="view or change supported power profile");a.add_argument("mode",nargs="?",choices=("list","current",*PROFILES),default="current")
 a=sub.add_parser("game",help="launch an explicitly chosen game with GameMode");a.add_argument("--hud",action="store_true",help="enable MangoHud");a.add_argument("command",nargs=argparse.REMAINDER)
 a=sub.add_parser("cache",help="view or explicitly clean downloaded APT archives");a.add_argument("--clean",action="store_true")
 a=sub.add_parser("exe",help="open the experimental Curto EXE interpreter");a.add_argument("file",nargs="?")
 for key,desc in [("devices","list detected PCI and USB devices"),("services","show failed system services"),("logs","show recent local warning logs"),("files","open the file manager"),("audio","open audio mixer"),("net","network device status"),("space","mounted filesystem sizes"),("battery","battery charge if available"),("store","open Curto Store"),("support","open Curto Support"),("tools","open Curto Tools"),("settings","open Curto Settings")]:
  sub.add_parser(key,help=desc)
 return p
def main(argv=None):
 args=list(sys.argv[1:] if argv is None else argv)
 alias={"curto-info":"status","curto-update":"update","curto-doctor":"doctor","curto-game":"game"}
 invoked=Path(sys.argv[0]).name
 if invoked in alias:args.insert(0,alias[invoked])
 p=parser()
 if args==["--self-test"]:
  assert PKG.fullmatch("blender") and not PKG.fullmatch("--force")
  assert p.parse_args(["update","--apply"]).apply
  assert p.parse_args(["game","--hud","--","demo"]).hud
  assert "memory_total_mib" in status_data()
  print("CURTO_CLI_OK");return 0
 a=p.parse_args(args)
 if not a.action or a.action=="help":p.print_help();return 0
 if a.action=="version":print("Curto OS Liquid "+VERSION);return 0
 if a.action in ("status","info"):
  data=status_data()
  if a.json:print(json.dumps(data,indent=2))
  else:
   for key,val in data.items():print(f"{key:23} {val}")
  return 0
 if a.action=="doctor":
  rows=doctor()
  if a.json:print(json.dumps(rows,ensure_ascii=False,indent=2))
  else:
   for r in rows:print(f'[{r["state"]}] {r["check"]}\n{r["detail"]}\n')
  return 0
 if a.action=="update":
  if not a.apply:
   rc=call(["apt","list","--upgradable"]);print("Cached package list. Use curto update --apply to refresh and apply updates.");return rc
  print("Refreshing signed APT repositories. The package manager will ask before installing upgrades.")
  rc=root_command(["apt-get","update"])
  return rc or root_command(["apt-get","upgrade"])
 if a.action in ("install","remove"):
  if not all(PKG.fullmatch(x) for x in a.packages):p.error("invalid package name")
  return root_command(["apt-get",a.action,*a.packages])
 if a.action=="search":return call(["apt-cache","search"," ".join(re.escape(x) for x in a.query)])
 if a.action=="profile":
  if not executable("powerprofilesctl"):print("Power profiles unavailable on this system.");return 1
  if a.mode=="list":return call(["powerprofilesctl","list"])
  if a.mode=="current":return call(["powerprofilesctl","get"])
  return call(["powerprofilesctl","set",a.mode])
 if a.action=="game":
  cmd=a.command[1:] if a.command and a.command[0]=="--" else a.command
  if not cmd:p.error("choose a game: curto game --hud -- executable [arguments]")
  if os.geteuid()==0:print("Do not launch games as root.",file=sys.stderr);return 1
  gm=executable("gamemoderun");hud=executable("mangohud") if a.hud else None
  if not gm or (a.hud and not hud):print("GameMode or MangoHud is unavailable.",file=sys.stderr);return 1
  return call([gm,*([hud] if hud else []),*cmd])
 if a.action=="cache":
  if a.clean:
   print("Only downloaded APT package archives will be cleared.")
   return root_command(["apt-get","clean"])
  return call(["du","-sh","/var/cache/apt/archives"])
 if a.action=="net":return call(["nmcli","device","status"])
 if a.action=="space":return call(["df","-h","-x","tmpfs","-x","devtmpfs"])
 if a.action=="battery":
  bats=sorted(Path("/sys/class/power_supply").glob("BAT*"))
  if not bats:print("No battery detected.");return 0
  for b in bats:print(b.name,read(b/"capacity","?")+"%",read(b/"status",""))
  return 0
 if a.action=="devices":
  print("PCI devices:");rc=call(["lspci","-nn"]);print("\nUSB devices:");return call(["lsusb"]) or rc
 if a.action=="services":return call(["systemctl","--failed","--no-pager"])
 if a.action=="logs":return call(["journalctl","-b","-p","warning","-n","50","--no-pager"])
 if a.action=="files":return gui("xdg-open",str(Path.home()))
 if a.action=="audio":return gui("pavucontrol")
 if a.action=="exe":return gui("curto-exe",*([a.file] if a.file else []))
 if a.action=="store":return gui("curto-store")
 if a.action in ("support","settings"):return gui("curto-center")
 if a.action=="tools":return gui("curto-tools")
 return 1
if __name__=="__main__":sys.exit(main())
