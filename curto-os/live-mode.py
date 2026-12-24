#!/usr/bin/python3
import configparser, pathlib, pwd, subprocess
mode=subprocess.check_output(['/usr/local/bin/curto-legacy-mode'],text=True).strip()
if mode!='lite':
    print('CURTO_LIVE_BALANCED')
    raise SystemExit(0)
if not pathlib.Path('/usr/share/xsessions/xfce.desktop').exists():
    raise SystemExit('XFCE session missing')
# Casper has already populated the live user's account and SDDM's config.
user=pwd.getpwuid(1000)
if not user.pw_dir.startswith('/home/'):
    raise SystemExit('Live user missing')
path=pathlib.Path('/etc/sddm.conf')
cfg=configparser.ConfigParser(interpolation=None,strict=False)
cfg.optionxform=str
if path.exists():cfg.read(path)
if not cfg.has_section('Autologin'):cfg.add_section('Autologin')
cfg.set('Autologin','User',user.pw_name)
cfg.set('Autologin','Session','xfce.desktop')
cfg.set('Autologin','Relogin','false')
tmp=path.with_suffix('.curto-tmp')
with tmp.open('w') as f:cfg.write(f)
tmp.replace(path)
print('CURTO_LIVE_LITE '+user.pw_name)
