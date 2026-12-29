#!/usr/bin/python3
import os,sys,subprocess
if os.geteuid()!=0 or len(sys.argv)!=2:sys.exit(2)
base=["/usr/bin/apt-get","-o","Dpkg::Options::=--force-confold"]
actions={
 "refresh":[base+["update"]],
 "configure":[["/usr/bin/dpkg","--configure","-a"]],
 "repair":[["/usr/bin/dpkg","--configure","-a"],base+["--no-remove","-y","-f","install"]],
 "reinstall":[base+["update"],base+["--no-remove","-y","--reinstall","install","curto-cli","curto-center","curto-store","curto-tools","curto-exe","curto-vpn","curto-diagnostics","curto-cursor","curto-shell","curto-suite"]],
 "network":[["/usr/bin/systemctl","restart","NetworkManager.service"]],
 "portal-on":[["/usr/libexec/curto-diagnostics-preference","on"],["/usr/bin/systemctl","start","curto-diagnostics.service"]],
 "portal-off":[["/usr/libexec/curto-diagnostics-preference","off"],["/usr/bin/systemctl","stop","curto-diagnostics.service"]]
}
if sys.argv[1] not in actions:sys.exit(2)
env={"PATH":"/usr/sbin:/usr/bin:/sbin:/bin","LANG":"C.UTF-8","DEBIAN_FRONTEND":"noninteractive"}
for args in actions[sys.argv[1]]:
    print("Running:", " ".join(args),flush=True)
    res=subprocess.run(args,env=env)
    if res.returncode:
        # A failed configure can be caused by missing dependencies; the subsequent
        # apt repair can resolve them. Never ignore other failures.
        if sys.argv[1]=="repair" and args[0]=="/usr/bin/dpkg":continue
        sys.exit(res.returncode)
sys.exit(0)
