#!/usr/bin/python3
import os,sys,shutil,subprocess,re
from pathlib import Path
from PyQt5.QtCore import Qt,QTimer,QProcess
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QFrame,QVBoxLayout,QHBoxLayout,QGridLayout,QPushButton,QProgressBar,QComboBox,QTextEdit,QMessageBox,QFileDialog,QCheckBox,QTabWidget)
def read(path,default=""):
 try:return Path(path).read_text(errors="replace").strip()
 except OSError:return default
def which(n):
 return shutil.which(n) or ("/usr/games/"+n if os.access("/usr/games/"+n,os.X_OK) else None)
class Tools(QWidget):
 def __init__(self,test=False):
  super().__init__();self.setObjectName("root");self.setWindowTitle("Curto Tools");self.resize(970,630);self.setMinimumSize(720,520);self.jobs={};self.last=None
  self.setStyleSheet("""
  QWidget#root{background:#0b0e1c;} QWidget{color:#eaf1ff;font-size:14px;}
  QFrame#card{background:#19243a;border:1px solid #3c5374;border-radius:16px;}
  QLabel{background:transparent;} QLabel#heading{font-size:30px;font-weight:700;color:#eaf8ff;} QLabel#muted{color:#b4cbe6;}
  QTabWidget::pane{border:1px solid #3a4b70;background:#131a2d;border-radius:10px;}
  QTabBar::tab{background:#1b2b45;color:#d4e5ff;padding:11px 22px;margin:2px;border-radius:8px;}
  QTabBar::tab:selected{background:#34597b;color:#b1f5ff;}
  QPushButton{background:#263e59;color:white;border:1px solid #50789d;border-radius:9px;padding:10px;} QPushButton:hover{background:#3a688c;} QPushButton:disabled{color:#7d92ac;}
  QComboBox{background:#102039;border:1px solid #52789b;border-radius:9px;padding:8px;} QComboBox QAbstractItemView{background:#182941;color:#fff;}
  QProgressBar{border:1px solid #49668a;border-radius:8px;background:#1a293e;color:white;text-align:center;min-height:20px;} QProgressBar::chunk{background:#55bcd6;border-radius:7px;}
  QTextEdit{background:#0e192c;color:#dbecff;border:1px solid #405b7b;border-radius:10px;}
  QMessageBox{background:#152139;}
  """)
  l=QVBoxLayout(self);l.setContentsMargins(22,18,22,18);l.setSpacing(13)
  title=QLabel("Curto Tools");title.setObjectName("heading");l.addWidget(title)
  sub=QLabel("Мониторинг · производительность · диагностика");sub.setObjectName("muted");l.addWidget(sub)
  self.tabs=QTabWidget();l.addWidget(self.tabs,1)
  dash=QWidget();grid=QGridLayout(dash);grid.setContentsMargins(17,17,17,17);grid.setSpacing(12);self.meters={}
  for i,key in enumerate(["Процессор","Память","Диск","Батарея"]):
   card=QFrame();card.setObjectName("card");cl=QVBoxLayout(card);cl.setContentsMargins(17,14,17,14);cl.setSpacing(10)
   name=QLabel(key);name.setStyleSheet("font-size:19px;font-weight:600");cl.addWidget(name)
   bar=QProgressBar();bar.setRange(0,100);cl.addWidget(bar)
   text=QLabel("Проверяем…");text.setObjectName("muted");text.setWordWrap(True);cl.addWidget(text)
   cl.addStretch();self.meters[key]=(bar,text);grid.addWidget(card,i//2,i%2)
  self.tabs.addTab(dash,"Ресурсы")
  perf=QWidget();v=QVBoxLayout(perf);v.setContentsMargins(20,18,20,18);v.setSpacing(13)
  self.profile_status=QLabel("Текущий профиль: —");self.profile_status.setWordWrap(True);v.addWidget(self.profile_status)
  row=QHBoxLayout();self.profile=QComboBox()
  for name,k in [("Сбалансированный","balanced"),("Производительность","performance"),("Экономия энергии","power-saver")]:self.profile.addItem(name,k)
  row.addWidget(self.profile,1);apply=QPushButton("Применить");apply.clicked.connect(self.apply_profile);row.addWidget(apply);v.addLayout(row)
  profile_info=QLabel("Доступность профилей зависит от оборудования. Изменения применяются через системную службу управления питанием.");profile_info.setWordWrap(True);v.addWidget(profile_info)
  self.game_status=QLabel("GameMode: "+("установлен" if which("gamemoderun") else "не установлен"));self.game_status.setWordWrap(True);v.addWidget(self.game_status)
  status=QPushButton("Проверить GameMode");status.clicked.connect(self.check_game);v.addWidget(status)
  self.hud=QCheckBox("Включить MangoHud при запуске игры");self.hud.setEnabled(bool(which("mangohud")));v.addWidget(self.hud)
  run=QPushButton("Выбрать и запустить игру");run.clicked.connect(self.launch_game);v.addWidget(run);v.addStretch()
  self.tabs.addTab(perf,"Режим игры")
  diag=QWidget();d=QVBoxLayout(diag);d.setContentsMargins(17,17,17,17)
  label=QLabel("Проверка пакетов, сети, служб и свободного места. Отчёт остаётся на компьютере.");label.setWordWrap(True);d.addWidget(label)
  self.report=QTextEdit();self.report.setReadOnly(True);d.addWidget(self.report,1)
  row=QHBoxLayout();check=QPushButton("Запустить диагностику");check.clicked.connect(self.diagnose);row.addWidget(check)
  copy=QPushButton("Скопировать отчёт");copy.clicked.connect(lambda:QApplication.clipboard().setText(self.report.toPlainText()));row.addWidget(copy);d.addLayout(row);self.tabs.addTab(diag,"Диагностика")
  service=QWidget();s=QVBoxLayout(service);s.setContentsMargins(17,17,17,17);s.setSpacing(10)
  self.cache_status=QLabel("Кэш установочных пакетов APT");self.cache_status.setWordWrap(True);s.addWidget(self.cache_status)
  cache=QPushButton("Очистить кэш APT");cache.clicked.connect(self.clean_cache);s.addWidget(cache)
  row=QHBoxLayout();devices=QPushButton("Устройства PCI и USB");devices.clicked.connect(lambda:self.local_report("devices"));row.addWidget(devices)
  failures=QPushButton("Службы с ошибками");failures.clicked.connect(lambda:self.local_report("services"));row.addWidget(failures);s.addLayout(row)
  audio=QPushButton("Настройка звука");audio.clicked.connect(lambda:self.launch(["pavucontrol"]));s.addWidget(audio)
  self.service_report=QTextEdit();self.service_report.setReadOnly(True);s.addWidget(self.service_report,1)
  self.tabs.addTab(service,"Обслуживание");self.refresh_cache()
  quick=QHBoxLayout()
  for label,args in [("Магазин",["curto-store"]),("Поддержка",["curto-center"]),("Обновления",["curto-center","--updates"]),("Windows EXE",["curto-exe"])]:
   b=QPushButton(label);b.clicked.connect(lambda checked=False,a=args:self.launch(a));quick.addWidget(b)
  l.addLayout(quick)
  self.timer=QTimer(self);self.timer.timeout.connect(self.refresh);self.timer.start(1500);self.refresh()
  if not test:QTimer.singleShot(100,self.get_profile)
 def launch(self,args):
  if os.geteuid()==0:QMessageBox.warning(self,"Curto Tools","Запускайте приложения из обычного рабочего стола, не от root.");return
  try:subprocess.Popen(args,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  except OSError as e:QMessageBox.warning(self,"Curto Tools",str(e))
 def run(self,key,args,done):
  if key in self.jobs:return
  p=QProcess(self);self.jobs[key]=p
  def finish(code,status):
   if self.jobs.get(key) is not p:return
   out=bytes(p.readAllStandardOutput()).decode("utf-8","replace");err=bytes(p.readAllStandardError()).decode("utf-8","replace");self.jobs.pop(key,None);p.deleteLater();done(code,out,err)
  p.finished.connect(finish);p.errorOccurred.connect(lambda e:finish(127,0) if e==QProcess.FailedToStart else None);p.start(args[0],args[1:])
 def meter(self,key,num,description,available=True):
  bar,text=self.meters[key];bar.setEnabled(available);bar.setValue(max(0,min(100,int(num))));text.setText(description)
 def refresh(self):
  raw=read("/proc/stat").splitlines()
  if raw:
   try:
    vals=[int(x) for x in raw[0].split()[1:]];total=sum(vals[:8]);idle=vals[3]+vals[4];current=(total,idle)
    busy=100*(1-(idle-self.last[1])/max(1,total-self.last[0])) if self.last else 0
    self.last=current;self.meter("Процессор",busy,f"Логических ядер: {os.cpu_count() or 0}")
   except (ValueError,IndexError):self.meter("Процессор",0,"Данные недоступны",False)
  else:self.meter("Процессор",0,"Данные недоступны",False)
  mem={}
  for line in read("/proc/meminfo").splitlines():
   m=re.match(r"^(\w+):\s+(\d+)",line)
   if m:mem[m.group(1)]=int(m.group(2))
  total=mem.get("MemTotal",0);used=max(0,total-mem.get("MemAvailable",0))
  self.meter("Память",100*used/max(1,total),f"{used/1048576:.1f} / {total/1048576:.1f} ГиБ" if total else "Данные недоступны",bool(total))
  disk=shutil.disk_usage("/");self.meter("Диск",100*disk.used/max(1,disk.total),f"Свободно {disk.free/1073741824:.1f} ГиБ")
  bats=sorted(Path("/sys/class/power_supply").glob("BAT*"))
  if bats:
   try:self.meter("Батарея",int(read(bats[0]/"capacity","0")),read(bats[0]/"status",""))
   except ValueError:self.meter("Батарея",0,"Данные недоступны",False)
  else:self.meter("Батарея",0,"Батарея не обнаружена",False)
 def get_profile(self):
  self.run("profile",["powerprofilesctl","get"],lambda c,o,e:self.profile_status.setText("Текущий профиль: "+o.strip() if c==0 else "Профили недоступны на этом устройстве."))
 def apply_profile(self):
  mode=self.profile.currentData()
  if mode not in ("balanced","performance","power-saver"):return
  def done(c,o,e):
   if c:QMessageBox.warning(self,"Профиль",e.strip() or "Этот профиль недоступен.")
   self.get_profile()
  self.run("set-profile",["powerprofilesctl","set",mode],done)
 def check_game(self):
  exe=which("gamemoded")
  if not exe:self.game_status.setText("GameMode не установлен.");return
  self.run("gamemode",[exe,"-s"],lambda c,o,e:self.game_status.setText((o+e).strip() or ("GameMode работает" if c==0 else "GameMode не активен")))
 def launch_game(self):
  exe,_=QFileDialog.getOpenFileName(self,"Выберите исполняемый файл игры")
  if not exe:return
  if not os.path.isfile(exe) or not os.access(exe,os.X_OK):QMessageBox.warning(self,"Игра","Выберите исполняемый файл.");return
  gm=which("gamemoderun");hud=which("mangohud") if self.hud.isChecked() else None
  if not gm:QMessageBox.warning(self,"Игра","GameMode недоступен.");return
  self.launch([gm,*([hud] if hud else []),exe])
 def refresh_cache(self):
  try:size=sum(p.stat().st_size for p in Path("/var/cache/apt/archives").glob("*.deb") if p.is_file())
  except OSError:size=0
  self.cache_status.setText(f"Кэш APT: {size/1048576:.1f} МиБ. Очистка не удаляет установленные программы или личные файлы.")
 def clean_cache(self):
  if QMessageBox.question(self,"Очистка APT","Удалить только скачанные архивы пакетов из системного кэша?")!=QMessageBox.Yes:return
  def done(c,o,e):
   self.refresh_cache();self.service_report.setPlainText("Кэш успешно очищен." if c==0 else (e or "Действие отменено или недоступно."))
  self.run("cache",["pkexec","/usr/libexec/curto-admin","clean-cache"],done)
 def local_report(self,action):
  if action not in ("devices","services"):return
  self.service_report.setPlainText("Получаем локальные данные…")
  self.run("service-report",["curto",action],lambda c,o,e:self.service_report.setPlainText(o+e))
 def diagnose(self):
  self.report.setPlainText("Выполняем локальную диагностику…")
  self.run("doctor",["curto","doctor"],lambda c,o,e:self.report.setPlainText(o+e))
def main():
 app=QApplication(sys.argv);test="--self-test" in sys.argv;w=Tools(test);w.show()
 if test:
  app.processEvents();assert w.tabs.count()==4
  assert w.grab().save("/tmp/curto-tools-preview.png");print("CURTO_TOOLS_UI_OK");return 0
 return app.exec_()
if __name__=="__main__":sys.exit(main())
