#!/usr/bin/python3
import os,sys,subprocess
from pathlib import Path
from PyQt5.QtCore import Qt,QProcess,QTimer
from PyQt5.QtGui import QIcon,QPixmap
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QFrame,QVBoxLayout,QHBoxLayout,QGridLayout,QStackedWidget,QPushButton,QComboBox,QLineEdit,QRadioButton,QButtonGroup,QMessageBox,QScrollArea,QCheckBox)

OPTIONS=[
 ("curto","CURTO (BETA)","Наша оболочка • X11, собственная панель и меню","Our desktop shell • X11, original dock and launcher",False),
 ("liquid","LIQUID","Стекло, эффекты и гибкая настройка","Glass, effects and customization",False),
 ("kde","KDE PLASMA","Классический Plasma","Classic Plasma",False),
 ("xfce","XFCE LITE","Для слабых ПК","Lightweight desktop",False),
 ("gnome","GNOME","Минимализм • требуется интернет","Minimal desktop • internet required",True),
 ("cinnamon","CINNAMON","Привычный стиль • требуется интернет","Traditional desktop • internet required",True)]
ART=Path("/usr/share/calamares/branding/curto")

class Wizard(QWidget):
 def __init__(self):
  super().__init__()
  self.setWindowTitle("Curto OS | Setup")
  self.setWindowIcon(QIcon(str(ART/"logo.png")))
  self.resize(930,640);self.setMinimumSize(700,500)
  self.ru=True;self.words=[];self.proc=None;self.page=0
  self.setStyleSheet("""
  QWidget#root {background:#0b0e1c;color:#eaf1ff;}
  QWidget {font-size:14px;color:#eaf1ff;}
  QFrame#rail {background:#151b30;border:1px solid #29334c;border-radius:20px;}
  QFrame#panel {background:#131a2d;border:1px solid #354464;border-radius:20px;}
  QFrame#tile {background:#1b2440;border:1px solid #3b4e73;border-radius:14px;}
  QLabel {background:transparent;}
  QLabel#muted {color:#b3c4e0;}
  QLabel#headline {font-size:31px;font-weight:700;color:#f5f8ff;}
  QLabel#logo {font-size:24px;font-weight:700;color:#92e9ff;}
  QLabel#step {padding:8px;color:#8398bb;border-radius:8px;}
  QLabel#active {padding:8px;background:#243957;color:#9cefff;border:1px solid #417ca2;border-radius:8px;font-weight:600;}
  QPushButton {background:#22354d;border:1px solid #49668a;border-radius:11px;padding:10px 15px;color:#fff;}
  QPushButton:hover {background:#334f70;}
  QPushButton#primary {background:#65d9ee;color:#082037;font-weight:700;border:1px solid #b1f5ff;}
  QPushButton#primary:hover {background:#a0edff;}
  QPushButton:disabled {background:#202b3e;color:#7490ac;}
  QComboBox,QLineEdit {background:#0e172c;color:#eef6ff;border:1px solid #48668b;border-radius:9px;padding:9px;}
  QComboBox QAbstractItemView {background:#14263f;selection-background-color:#37618b;color:#fff;}
  QRadioButton,QCheckBox {font-weight:600;spacing:9px;}
  QRadioButton::indicator {width:18px;height:18px;border:2px solid #6889b2;border-radius:10px;background:#13203b;}
  QRadioButton::indicator:checked {background:#64d9ee;border:2px solid #b5f6ff;}
  QScrollArea {border:0;background:transparent;}
  QMessageBox {background:#131a2d;}
  """)
  self.setObjectName("root")
  outer=QHBoxLayout(self);outer.setContentsMargins(18,18,18,18);outer.setSpacing(16)
  rail=QFrame();rail.setObjectName("rail");rail.setFixedWidth(200);r=QVBoxLayout(rail);r.setContentsMargins(16,18,16,18);r.setSpacing(10)
  icon=QLabel();pm=QPixmap(str(ART/"logo.png"));icon.setPixmap(pm.scaled(66,66,Qt.KeepAspectRatio,Qt.SmoothTransformation));r.addWidget(icon)
  title=QLabel("CURTO OS");title.setObjectName("logo");r.addWidget(title)
  version=QLabel("LIQUID / SETUP 1.1");version.setObjectName("muted");r.addWidget(version);r.addSpacing(15)
  self.steps=[]
  for ru,en in [("Начало","Welcome"),("Сеть","Network"),("Рабочий стол","Desktop"),("Проверка","Review")]:
   l=QLabel();self.bind(l,ru,en);self.steps.append(l);r.addWidget(l)
  r.addStretch()
  language=QComboBox();language.addItems(["Русский","English"]);language.currentIndexChanged.connect(self.change_lang);r.addWidget(language)
  outer.addWidget(rail)
  panel=QFrame();panel.setObjectName("panel");body=QVBoxLayout(panel);body.setContentsMargins(23,21,23,21);body.setSpacing(13)
  self.stack=QStackedWidget();body.addWidget(self.stack,1)
  self.welcome()
  self.network()
  self.desktop()
  self.review()
  nav=QHBoxLayout();self.cancel=QPushButton();self.bind(self.cancel,"Выход","Exit");self.cancel.clicked.connect(self.exit_wizard);nav.addWidget(self.cancel)
  nav.addStretch();self.back=QPushButton();self.bind(self.back,"Назад","Back");self.back.clicked.connect(lambda:self.set_page(self.page-1));nav.addWidget(self.back)
  self.next=QPushButton();self.next.setObjectName("primary");self.next.clicked.connect(self.advance);nav.addWidget(self.next);body.addLayout(nav)
  outer.addWidget(panel,1);self.set_page(0)
 def tr(self,ru,en):return ru if self.ru else en
 def bind(self,w,ru,en):
  self.words.append((w,ru,en));w.setText(self.tr(ru,en));return w
 def label(self,ru,en,style=None):
  w=QLabel();self.bind(w,ru,en);w.setWordWrap(True)
  if style:w.setObjectName(style)
  return w
 def change_lang(self,i):
  self.ru=(i==0)
  for w,ru,en in self.words:w.setText(self.tr(ru,en))
  self.set_page(self.page)
 def layout_page(self,title_ru,title_en,sub_ru,sub_en):
  w=QWidget();layout=QVBoxLayout(w);layout.setContentsMargins(0,0,0,0);layout.setSpacing(11)
  layout.addWidget(self.label(title_ru,title_en,"headline"));layout.addWidget(self.label(sub_ru,sub_en,"muted"))
  self.stack.addWidget(w);return layout
 def welcome(self):
  l=self.layout_page("Собери свою систему","Build your system","Выбор окружения, сети и дальнейшая безопасная установка.","Choose your desktop, network and continue to installation.")
  hero=QLabel();pm=QPixmap(str(ART/"welcome.png"));hero.setPixmap(pm.scaled(530,202,Qt.KeepAspectRatio,Qt.SmoothTransformation));hero.setAlignment(Qt.AlignCenter);l.addWidget(hero)
  l.addWidget(self.label("Игровые инструменты GameMode и MangoHud доступны в системе. Разделы диска будут выбраны на следующем этапе.","GameMode and MangoHud are included. Disk partitions are selected in the following installation stage."))
  l.addStretch()
 def network(self):
  l=self.layout_page("Подключение к сети","Connect to a network","Можно установить без интернета. Для GNOME и Cinnamon сеть обязательна.","Offline installation is available. GNOME and Cinnamon need internet.")
  row=QHBoxLayout();self.ssid=QComboBox();self.ssid.setEditable(True);self.ssid.setInsertPolicy(QComboBox.NoInsert);self.ssid.lineEdit().setPlaceholderText("SSID");row.addWidget(self.ssid,1)
  self.scanbtn=QPushButton();self.bind(self.scanbtn,"Найти сети","Scan Wi-Fi");self.scanbtn.clicked.connect(self.scan);row.addWidget(self.scanbtn);l.addLayout(row)
  row=QHBoxLayout();self.password=QLineEdit();self.password.setEchoMode(QLineEdit.Password);self.password.setPlaceholderText("Wi-Fi password / Пароль");row.addWidget(self.password,1)
  self.connectbtn=QPushButton();self.bind(self.connectbtn,"Подключить","Connect");self.connectbtn.clicked.connect(self.connect_wifi);row.addWidget(self.connectbtn);l.addLayout(row)
  self.net_status=self.label("Введите имя сети или запустите поиск. Проводное соединение также поддерживается.","Enter a network name or scan. Wired networking is also supported.","muted");l.addWidget(self.net_status)
  l.addStretch()
 def desktop(self):
  l=self.layout_page("Выбери рабочий стол","Choose your desktop","Liquid — рекомендуемый вариант. Все окружения можно выбрать на экране входа, если они установлены.","Liquid is recommended. Installed environments can be selected on the login screen.")
  scroll=QScrollArea();scroll.setWidgetResizable(True);container=QWidget();grid=QGridLayout(container);grid.setContentsMargins(2,2,2,2);grid.setSpacing(10)
  self.group=QButtonGroup(self);self.cards={}
  for i,(key,name,ru,en,online) in enumerate(OPTIONS):
   tile=QFrame();tile.setObjectName("tile");col=QVBoxLayout(tile);col.setContentsMargins(12,9,12,9);col.setSpacing(5)
   radio=QRadioButton(name);self.group.addButton(radio);self.cards[key]=radio;col.addWidget(radio);col.addWidget(self.label(ru,en,"muted"))
   grid.addWidget(tile,i//2,i%2)
  self.cards["liquid"].setChecked(True);scroll.setWidget(container);l.addWidget(scroll,1)
  tools=QFrame();tools.setObjectName("tile");options=QVBoxLayout(tools);options.setContentsMargins(12,9,12,9)
  self.diagnostics=QCheckBox();self.bind(self.diagnostics,"Включить локальную диагностику (localhost:7192)","Enable local diagnostics (localhost:7192)");self.diagnostics.setChecked(True);options.addWidget(self.diagnostics)
  options.addWidget(self.label("Проверка системы и восстановление. Только на этом компьютере; можно изменить позже.","System health and recovery. Local computer only; change later in Curto Recovery.","muted"));l.addWidget(tools)
 def review(self):
  l=self.layout_page("Всё готово к установке","Ready to continue","Далее выберите язык системы, часовой пояс, клавиатуру, диск и учётную запись.","Next, select your language, time zone, keyboard, disk and user account.")
  self.review_text=QLabel();self.review_text.setWordWrap(True);l.addWidget(self.review_text)
  l.addWidget(self.label("Внимание: установка с удалением разделов стирает данные на выбранном диске. Проверьте резервные копии и внимательно подтвердите разметку.","Warning: erasing partitions destroys data on the selected disk. Check backups and review all partition changes."))
  l.addStretch()
 def choice(self):
  return next((k for k,b in self.cards.items() if b.isChecked()),"liquid")
 def set_page(self,n):
  self.page=max(0,min(3,n));self.stack.setCurrentIndex(self.page)
  for i,w in enumerate(self.steps):
   w.setObjectName("active" if i==self.page else "step");w.style().unpolish(w);w.style().polish(w)
  self.back.setEnabled(self.page>0 and self.proc is None)
  self.next.setEnabled(self.proc is None)
  self.next.setText(self.tr("Перейти к разметке","Continue to installer") if self.page==3 else self.tr("Далее","Next"))
  if self.page==3:self.review_text.setText(self.tr("Рабочий стол: ","Desktop: ")+self.choice().upper()+"\n"+self.tr("Локальная диагностика: ","Local diagnostics: ")+(self.tr("включена","enabled") if self.diagnostics.isChecked() else self.tr("выключена","disabled"))+"\n"+self.tr("Ничего на диске ещё не изменено.","No disk changes have been made yet."))
 def run_nm(self,args,callback):
  if self.proc:return
  p=QProcess(self);self.proc=p;self.scanbtn.setEnabled(False);self.connectbtn.setEnabled(False);self.set_page(self.page)
  def done(code,status):
   if self.proc is not p:return
   out=bytes(p.readAllStandardOutput()).decode("utf-8","replace")
   self.proc=None;p.deleteLater();self.scanbtn.setEnabled(True);self.connectbtn.setEnabled(True);self.set_page(self.page);callback(code,out)
  p.finished.connect(done);p.errorOccurred.connect(lambda e:done(127,0) if e==QProcess.FailedToStart else None)
  p.start("/usr/bin/nmcli",args)
 def scan(self):
  self.net_status.setText(self.tr("Поиск Wi-Fi…","Scanning Wi-Fi…"))
  def done(code,out):
   if code!=0:self.net_status.setText(self.tr("Адаптер Wi-Fi не найден или недоступен.","No Wi-Fi adapter found or scan unavailable."));return
   self.ssid.clear();self.ssid.addItems(list(dict.fromkeys(x for x in out.splitlines() if x.strip())))
   self.net_status.setText(self.tr("Выберите сеть или введите имя вручную.","Select or type a network name."))
  self.run_nm(["-w","15","-t","-e","no","-f","SSID","device","wifi","list","--rescan","yes"],done)
 def connect_wifi(self):
  ssid=self.ssid.currentText()
  if not ssid.strip():self.net_status.setText(self.tr("Укажите имя сети.","Enter a network name."));return
  args=["-w","45","device","wifi","connect",ssid]
  if self.password.text():args.extend(["password",self.password.text()])
  self.password.clear();self.net_status.setText(self.tr("Подключение…","Connecting…"))
  self.run_nm(args,lambda code,out:self.net_status.setText(self.tr("Wi-Fi подключён.","Wi-Fi connected.") if code==0 else self.tr("Не удалось подключиться. Проверьте пароль.","Could not connect. Check the password.")))
 def setup_config(self):
  mode='on' if self.diagnostics.isChecked() else 'off'
  return 'dontChroot: false\ntimeout: 3600\nscript:\n  - "/usr/local/sbin/curto-configure '+self.choice()+' '+mode+'"\n'
 def advance(self):
  if self.proc:return
  if self.page<3:self.set_page(self.page+1);return
  choice=self.choice()
  if choice in ("gnome","cinnamon"):
   try:subprocess.run(["getent","hosts","archive.ubuntu.com"],timeout=7,check=True,stdout=subprocess.DEVNULL)
   except (OSError,subprocess.SubprocessError):
    QMessageBox.warning(self,self.tr("Нужно подключение","Internet required"),self.tr("Подключите сеть или выберите офлайн-окружение.","Connect to the internet or select an offline desktop."));self.set_page(1);return
  try:Path("/etc/calamares/modules/curto.conf").write_text(self.setup_config())
  except OSError as e:QMessageBox.critical(self,"Curto OS",str(e));return
  QApplication.exit(0)
 def exit_wizard(self):
  if self.proc:self.proc.kill()
  QApplication.exit(1)
 def closeEvent(self,event):
  self.exit_wizard();event.accept()

app=QApplication(sys.argv)
w=Wizard()
if "--self-test" in sys.argv:
 assert w.stack.count()==4 and w.choice()=="liquid" and len(w.cards)==6
 assert w.diagnostics.isChecked() and "curto-configure liquid on" in w.setup_config()
 w.diagnostics.setChecked(False);w.set_page(3);assert "curto-configure liquid off" in w.setup_config() and "выключена" in w.review_text.text()
 w.diagnostics.setChecked(True)
 w.cards["curto"].setChecked(True);assert "curto-configure curto on" in w.setup_config()
 w.cards["liquid"].setChecked(True)
 w.show();app.processEvents()
 for i in range(4):
  w.set_page(i);app.processEvents();assert w.grab().save("/tmp/curto-installer-"+str(i)+".png")
 print("CURTO_INSTALLER_UI_OK")
 sys.exit(0)
w.show();sys.exit(app.exec_())
