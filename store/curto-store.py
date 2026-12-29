#!/usr/bin/python3
import sys,os,re,subprocess
from PyQt5.QtCore import Qt,QProcess,QProcessEnvironment,QTimer
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QFrame,QVBoxLayout,QHBoxLayout,QGridLayout,QScrollArea,QListWidget,QPushButton,QLineEdit,QComboBox,QMessageBox,QProgressBar,QTextEdit)
# name, APT package, Flatpak app ID, category, description, icon
APPS=[
 ("Curto Desktop Beta","curto-shell","","Curto","Собственная графическая оболочка Curto","preferences-desktop"),
 ("Curto Liquid Cursor","curto-cursor","","Curto","Фирменная тема курсоров","preferences-desktop-mouse"),
 ("Curto Recovery","curto-diagnostics","","Curto","Локальная диагностика и восстановление системы","utilities-system-monitor"),
 ("Curto VPN","curto-vpn","","Curto","VPN, Xray и импорт конфигураций провайдера","network-vpn"),
 ("Curto Settings","curto-center","","Curto","Поддержка, обновления и настройки учётной записи","preferences-system"),
 ("Curto Tools","curto-tools","","Curto","Диагностика, игровые профили и мониторинг","utilities-system-monitor"),
 ("Curto EXE Lab","curto-exe","","Curto","Экспериментальный запуск простых EXE без Wine","application-x-executable"),
 ("Curto CLI","curto-cli","","Curto","Команды системы и администрирования","utilities-terminal"),
 ("Steam","","com.valvesoftware.Steam","Игры","Игровая библиотека и магазин Steam","steam"),
 ("Prism Launcher","","org.prismlauncher.PrismLauncher","Игры","Менеджер экземпляров Minecraft; нужна учётная запись игры","org.prismlauncher.PrismLauncher"),
 ("Lutris","lutris","net.lutris.Lutris","Игры","Организация и запуск компьютерных игр","lutris"),
 ("SuperTuxKart","supertuxkart","net.supertuxkart.SuperTuxKart","Игры","Аркадные гонки","supertuxkart"),
 ("Minetest / Luanti","minetest","","Игры","Песочница с модами","minetest"),
 ("OpenTTD","openttd","org.openttd.OpenTTD","Игры","Транспортная стратегия","openttd"),
 ("RetroArch","retroarch","org.libretro.RetroArch","Игры","Интерфейс для эмуляторов","retroarch"),
 ("Blender","blender","org.blender.Blender","Графика","3D-моделирование и анимация","blender"),
 ("GIMP","gimp","org.gimp.GIMP","Графика","Редактирование изображений","gimp"),
 ("Krita","krita","org.kde.krita","Графика","Цифровое рисование","krita"),
 ("Inkscape","inkscape","org.inkscape.Inkscape","Графика","Векторная графика","inkscape"),
 ("Darktable","darktable","org.darktable.Darktable","Графика","Обработка фотографий","darktable"),
 ("OBS Studio","obs-studio","com.obsproject.Studio","Медиа","Запись экрана и трансляции","obs-studio"),
 ("Kdenlive","kdenlive","org.kde.kdenlive","Медиа","Монтаж видео","kdenlive"),
 ("VLC","vlc","org.videolan.VLC","Медиа","Видео и аудио проигрыватель","vlc"),
 ("Audacity","audacity","org.audacityteam.Audacity","Медиа","Редактирование звука","audacity"),
 ("LMMS","lmms","io.lmms.LMMS","Медиа","Создание музыки","lmms"),
 ("HandBrake","handbrake","fr.handbrake.ghb","Медиа","Конвертация видео","ghb"),
 ("LibreOffice","libreoffice","org.libreoffice.LibreOffice","Работа","Документы, таблицы и презентации","libreoffice-startcenter"),
 ("Okular","okular","org.kde.okular","Работа","Просмотр документов и PDF","okular"),
 ("Joplin","","net.cozic.joplin_desktop","Работа","Заметки и списки","net.cozic.joplin_desktop"),
 ("Thunderbird","thunderbird","org.mozilla.Thunderbird","Интернет","Почтовый клиент","thunderbird"),
 ("Chromium","","org.chromium.Chromium","Интернет","Веб-браузер Chromium","chromium"),
 ("Firefox","","org.mozilla.firefox","Интернет","Веб-браузер Firefox","firefox"),
 ("Telegram","","org.telegram.desktop","Интернет","Обмен сообщениями","telegram"),
 ("Discord","","com.discordapp.Discord","Интернет","Голосовое и текстовое общение","discord"),
 ("FileZilla","filezilla","org.filezillaproject.Filezilla","Интернет","FTP и SFTP клиент","filezilla"),
 ("Geany","geany","org.geany.Geany","Разработка","Редактор исходного кода","geany"),
 ("Kate","kate","org.kde.kate","Разработка","Текстовый редактор для разработки","kate"),
 ("Godot","","org.godotengine.Godot","Разработка","Движок для создания игр","godot"),
 ("GParted","gparted","", "Инструменты","Редактор разделов диска","gparted"),
 ("KeePassXC","keepassxc","org.keepassxc.KeePassXC","Инструменты","Локальный менеджер паролей","keepassxc"),
 ("KDE Connect","kdeconnect","org.kde.kdeconnect","Инструменты","Связь телефона с компьютером","kdeconnect"),
 ("Baobab","baobab","org.gnome.baobab","Инструменты","Анализ использования диска","baobab")]
CATEGORIES=["Все приложения","Curto","Игры","Графика","Медиа","Работа","Интернет","Разработка","Инструменты","Установленные","Обновления"]
FLAT_ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*\.[A-Za-z0-9_.-]+$")
APT_ID=re.compile(r"^[a-z0-9][a-z0-9+.-]*$")
def item(a,source):
 name,pkg,fid,cat,desc,icon=a
 return {"name":name,"id":pkg if source=="APT" else fid,"source":source,"cat":cat,"desc":desc,"icon":icon}
def match(a,q,cat):
 return (cat in ("Все приложения","Установленные") or a["cat"]==cat) and q.casefold() in " ".join((a["name"],a["id"],a["desc"])).casefold()
class Store(QWidget):
 def __init__(self,test=False):
  super().__init__()
  self.setWindowTitle("Curto Store");self.setWindowIcon(QIcon.fromTheme("system-software-install"));self.resize(1120,730);self.setMinimumSize(740,520)
  self.test=test;self.jobs={};self.busy=False;self.apt_known=set();self.apt_installed=set();self.flat_installed=set();self.flathub=False;self.flat_catalog=[];self.catalog_loaded=False;self.loaded_apt=False;self._log=""
  self.setObjectName("root")
  self.setStyleSheet("""
   QWidget#root{background:#0b0e1c;color:#ecf4ff;} QWidget{color:#eaf1ff;font-size:14px;}
   QFrame#rail{background:#151b30;border:1px solid #29334c;border-radius:20px;}
   QFrame#card{background:#19243a;border:1px solid #354969;border-radius:15px;}
   QFrame#hero{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #234469,stop:1 #302b58);border:1px solid #5b86b5;border-radius:16px;}
   QLabel{background:transparent;} QLabel#muted{color:#afc4e0;} QLabel#heading{font-size:28px;font-weight:700;color:#f5f8ff;}
   QLabel#brand{font-size:24px;font-weight:700;color:#8ce7ff;}
   QListWidget{background:transparent;border:0;outline:0;} QListWidget::item{padding:10px;border-radius:9px;} QListWidget::item:selected{background:#2c4965;color:#a6f1ff;}
   QLineEdit,QComboBox{background:#101b31;color:#f5f8ff;border:1px solid #4d688f;border-radius:10px;padding:8px;}
   QComboBox QAbstractItemView{background:#19243a;selection-background-color:#37618b;color:white;}
   QPushButton{background:#273c56;border:1px solid #52769a;border-radius:10px;color:#f0f8ff;padding:8px 13px;} QPushButton:hover{background:#355f80;}
   QPushButton#primary{background:#65d9ee;color:#082037;font-weight:700;border:1px solid #a7f4ff;} QPushButton#primary:hover{background:#9beaff;} QPushButton:disabled{background:#212e43;color:#7e94b1;border-color:#354660;}
   QScrollArea{border:0;background:transparent;} QScrollArea>QWidget>QWidget{background:transparent;}
   QTextEdit{background:#101b31;border:1px solid #435877;border-radius:8px;color:#d4e5ff;}
   QProgressBar{border:1px solid #49668a;border-radius:7px;background:#1a293e;color:white;text-align:center;} QProgressBar::chunk{background:#53b6d6;border-radius:6px;}
   QMessageBox{background:#18233a;}
  """)
  outer=QHBoxLayout(self);outer.setContentsMargins(17,17,17,17);outer.setSpacing(15)
  rail=QFrame();rail.setObjectName("rail");rail.setFixedWidth(190);r=QVBoxLayout(rail);r.setContentsMargins(12,18,12,14);r.setSpacing(12)
  brand=QLabel("CURTO STORE");brand.setObjectName("brand");r.addWidget(brand)
  small=QLabel("Liquid 1.1");small.setObjectName("muted");r.addWidget(small)
  self.nav=QListWidget();self.nav.addItems(CATEGORIES);r.addWidget(self.nav,1)
  self.remote_btn=QPushButton("Подключить Flathub");self.remote_btn.clicked.connect(self.enable_flathub);r.addWidget(self.remote_btn)
  full=QPushButton("Полный системный каталог");full.clicked.connect(lambda:self.launch(["plasma-discover"]));r.addWidget(full)
  outer.addWidget(rail)
  body=QVBoxLayout();body.setSpacing(12);outer.addLayout(body,1)
  top=QHBoxLayout();self.head=QLabel("Все приложения");self.head.setObjectName("heading");top.addWidget(self.head,1)
  self.sources=QComboBox();self.sources.addItems(["Все источники","APT · Ubuntu","Flathub"]);self.sources.currentIndexChanged.connect(self.render);top.addWidget(self.sources)
  body.addLayout(top)
  self.search=QLineEdit();self.search.setPlaceholderText("Поиск по названию, описанию или ID приложения");self.search_timer=QTimer(self);self.search_timer.setSingleShot(True);self.search_timer.setInterval(140);self.search_timer.timeout.connect(self.render)
  self.search.textChanged.connect(lambda _:self.search_timer.start());body.addWidget(self.search)
  self.count_label=QLabel("");self.count_label.setObjectName("muted");body.addWidget(self.count_label)
  self.hero=QFrame();self.hero.setObjectName("hero");h=QVBoxLayout(self.hero);h.setContentsMargins(16,12,16,12)
  title=QLabel("Играй. Создавай. Работай.");title.setStyleSheet("font-size:23px;font-weight:700;");h.addWidget(title)
  tagline=QLabel("Программы из системных репозиториев и Flathub.");tagline.setWordWrap(True);h.addWidget(tagline);body.addWidget(self.hero)
  self.scroll=QScrollArea();self.scroll.setWidgetResizable(True);self.content=QWidget();self.grid=QGridLayout(self.content);self.grid.setContentsMargins(0,0,0,0);self.grid.setSpacing(10);self.grid.setAlignment(Qt.AlignTop);self.scroll.setWidget(self.content);body.addWidget(self.scroll,1)
  self.status=QLabel("Выберите приложение или откройте обновления.");self.status.setWordWrap(True);self.status.setObjectName("muted");body.addWidget(self.status)
  self.progress=QProgressBar();self.progress.setRange(0,0);self.progress.hide();body.addWidget(self.progress)
  self.details=QTextEdit();self.details.setReadOnly(True);self.details.setMaximumHeight(105);self.details.hide();body.addWidget(self.details)
  self.log_btn=QPushButton("Подробности операции");self.log_btn.clicked.connect(lambda:self.details.setVisible(not self.details.isVisible()));body.addWidget(self.log_btn,0,Qt.AlignRight)
  self.nav.currentRowChanged.connect(self.render);self.nav.setCurrentRow(0)
  if not test:QTimer.singleShot(100,self.refresh_state)
 def launch(self,args):
  try:subprocess.Popen(args,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  except OSError as e:QMessageBox.warning(self,"Curto Store",str(e))
 def run(self,key,args,callback,live=False):
  if key in self.jobs:return
  p=QProcess(self);self.jobs[key]=p
  env=QProcessEnvironment.systemEnvironment();env.insert("LC_ALL","C");p.setProcessEnvironment(env)
  out=[];err=[]
  def read():
   a=bytes(p.readAllStandardOutput()).decode("utf-8","replace");b=bytes(p.readAllStandardError()).decode("utf-8","replace")
   if a:out.append(a)
   if b:err.append(b)
   if live and (a or b):
    self._log=(self._log+a+b)[-18000:];self.details.setPlainText(self._log)
    m=re.findall(r"(?:Percentage|Progress)\s*[:=]\s*(\d{1,3})",a+b,re.I)
    if m:
     self.progress.setRange(0,100);self.progress.setValue(min(100,int(m[-1])))
  def done(code,status):
   if self.jobs.get(key) is not p:return
   read();self.jobs.pop(key,None);p.deleteLater();callback(code,"".join(out),"".join(err))
  p.readyReadStandardOutput.connect(read);p.readyReadStandardError.connect(read);p.finished.connect(done);p.errorOccurred.connect(lambda e:done(127,0) if e==QProcess.FailedToStart else None)
  p.start(args[0],args[1:])
 def refresh_state(self):
  def apt(code,out,err):
   if code==0:self.apt_known=set(out.splitlines());self.loaded_apt=True
   self.render()
  def installed(code,out,err):
   self.apt_installed={s.split("\t")[0].split(":")[0] for s in out.splitlines() if "\tinstalled" in s};self.render()
  def flat(code,out,err):
   self.flat_installed=set(out.splitlines());self.render()
  def remotes(code,out,err):
   self.flathub="flathub" in out.splitlines()
   self.remote_btn.setText("Flathub подключён" if self.flathub else "Подключить Flathub")
   self.remote_btn.setEnabled(not self.flathub and not self.busy)
   self.render()
   if self.flathub and not self.catalog_loaded:self.load_flat_catalog()
  self.run("apt",["apt-cache","pkgnames"],apt)
  self.run("installed",["dpkg-query","-W","-f=${binary:Package}\\t${db:Status-Status}\\n"],installed)
  self.run("flat",["flatpak","--user","list","--app","--columns=application"],flat)
  self.run("remotes",["flatpak","--user","remotes","--columns=name"],remotes)
 def load_flat_catalog(self):
  def done(code,out,err):
   if code!=0:return
   data=[]
   for line in out.splitlines():
    parts=line.split("\t")
    if len(parts)>=2 and FLAT_ID.fullmatch(parts[0]):
     data.append({"name":parts[1] or parts[0],"id":parts[0],"source":"Flathub","cat":"Каталог","desc":parts[2] if len(parts)>2 else "Приложение Flathub","icon":parts[0]})
   self.flat_catalog=data;self.catalog_loaded=True;self.render()
  self.run("catalog",["flatpak","--user","remote-ls","--app","--columns=application,name,description","flathub"],done)
 def installed(self,a):
  return a["id"] in (self.apt_installed if a["source"]=="APT" else self.flat_installed)
 def items(self,cat,q,src):
  data=[]
  seen=set()
  for a in APPS:
   for s in ("APT","Flathub"):
    x=item(a,s);v=x["id"]
    if not v or (src==1 and s!="APT") or (src==2 and s!="Flathub"):continue
    if s=="APT" and self.loaded_apt and v not in self.apt_known and v not in self.apt_installed:continue
    if s=="Flathub" and src==0 and a[1] and (not self.loaded_apt or a[1] in self.apt_known) and not self.installed(x):continue
    if match(x,q,cat) and (cat!="Установленные" or self.installed(x)):
     data.append(x);seen.add((s,v))
  if src!=1 and (q or cat=="Установленные") and cat in ("Все приложения","Установленные"):
   for x in self.flat_catalog:
    if (x["source"],x["id"]) not in seen and match(x,q,cat) and (cat!="Установленные" or self.installed(x)):
     data.append(x);seen.add((x["source"],x["id"]))
     if len(data)>=100:break
  return data[:100]
 def clear(self):
  while self.grid.count():
   x=self.grid.takeAt(0)
   if x.widget():x.widget().deleteLater()
 def card(self,a):
  tile=QFrame();tile.setObjectName("card");layout=QVBoxLayout(tile);layout.setContentsMargins(13,11,13,11);layout.setSpacing(8)
  row=QHBoxLayout();icon=QLabel();ic=QIcon.fromTheme(a["icon"],QIcon.fromTheme("application-x-executable"));icon.setPixmap(ic.pixmap(44,44));icon.setFixedSize(44,44);row.addWidget(icon)
  col=QVBoxLayout();name=QLabel(a["name"]);name.setTextFormat(Qt.PlainText);name.setStyleSheet("font-size:17px;font-weight:700;");name.setWordWrap(True);col.addWidget(name)
  source=QLabel(a["source"]+(" · Установлено" if self.installed(a) else ""));source.setObjectName("muted");col.addWidget(source);row.addLayout(col,1);layout.addLayout(row)
  desc=QLabel(a["desc"]);desc.setTextFormat(Qt.PlainText);desc.setWordWrap(True);desc.setObjectName("muted");layout.addWidget(desc);layout.addStretch()
  button=QPushButton("Удалить" if self.installed(a) else "Установить");button.setObjectName("primary" if not self.installed(a) else "secondary");button.setEnabled(not self.busy and (a["source"]!="APT" or self.loaded_apt));button.clicked.connect(lambda checked=False,x=a:self.app_action(x))
  actions=QHBoxLayout()
  if self.installed(a):
   launch=QPushButton("Открыть");launch.clicked.connect(lambda checked=False,x=a:self.open_app(x));actions.addWidget(launch)
  actions.addWidget(button);layout.addLayout(actions)
  return tile
 def render(self,*args):
  if not hasattr(self,"grid"):return
  cat=CATEGORIES[max(0,self.nav.currentRow())];q=self.search.text().strip();src=self.sources.currentIndex();self.head.setText(cat);self.hero.setVisible(cat=="Все приложения" and not q);self.clear()
  if cat=="Обновления":
   self.count_label.setText("Обновление программ и системных пакетов")
   for i,(label,fun) in enumerate([("Проверить обновления Ubuntu",self.check_updates),("Установить системные обновления",lambda:self.launch(["plasma-discover","--mode","Update"])),("Обновить приложения Flatpak",self.update_flat),("Обновить каталог Flathub",self.refresh_flat)]):
    b=QPushButton(label);b.setEnabled(not self.busy);b.clicked.connect(fun);self.grid.addWidget(b,i,0,1,2)
   return
  rows=self.items(cat,q,src)
  if not rows:
   msg=QLabel("Ничего не найдено. Попробуйте другое название или подключите Flathub.");msg.setWordWrap(True);self.grid.addWidget(msg,0,0,1,2)
  columns=2 if self.width()>=900 else 1
  for i,a in enumerate(rows):self.grid.addWidget(self.card(a),i//columns,i%columns)
  self.grid.setColumnStretch(0,1)
  if columns==2:self.grid.setColumnStretch(1,1)
  self.count_label.setText(str(len(rows))+" приложений"+(" · Flathub подключён" if self.flathub else " · Flathub доступен по желанию"))
 def resizeEvent(self,event):
  super().resizeEvent(event)
  if hasattr(self,"grid") and ((event.oldSize().width()>=900)!=(event.size().width()>=900)):self.render()
 def transaction(self,label,args,callback=None):
  if self.busy:return
  self.busy=True;self.remote_btn.setEnabled(False);self._log="";self.details.clear();self.status.setText(label+"…");self.progress.setRange(0,0);self.progress.show();self.render()
  def done(code,out,err):
   self.busy=False;self.progress.hide();self.remote_btn.setEnabled(not self.flathub)
   self.status.setText(label+(" — готово." if code==0 else " — операция не завершена. Откройте подробности."))
   if code!=0:
    self.details.show();QMessageBox.warning(self,"Curto Store","Операция завершилась с ошибкой. Смотрите подробности.")
   if callback:callback(code)
   self.refresh_state()
  self.run("transaction",args,done,True)
 def enable_flathub(self):
  if self.flathub or self.busy:return
  if QMessageBox.question(self,"Flathub","Добавить внешний репозиторий Flathub только для текущего пользователя? Программы могут иметь собственные лицензии и разрешения.")!=QMessageBox.Yes:return
  self.transaction("Подключение Flathub",["flatpak","--user","remote-add","--if-not-exists","flathub","https://flathub.org/repo/flathub.flatpakrepo"])
 def open_app(self,a):
  if not self.installed(a):return
  if a["source"]=="Flathub":
   if FLAT_ID.fullmatch(a["id"]):self.launch(["flatpak","run",a["id"]])
   return
  if not APT_ID.fullmatch(a["id"]):return
  def done(code,out,err):
   desktop=[x for x in out.splitlines() if x.startswith("/usr/share/applications/") and x.endswith(".desktop") and os.path.isfile(x)]
   if code==0 and desktop:self.launch(["gio","launch",desktop[0]])
   else:QMessageBox.information(self,"Curto Store","Запустите приложение через меню системы.")
  self.run("open-app",["dpkg-query","-L",a["id"]],done)
 def app_action(self,a):
  if self.busy:return
  v=a["id"];remove=self.installed(a)
  if a["source"]=="APT":
   if not APT_ID.fullmatch(v) or not any(x[1]==v for x in APPS):return
   if remove:
    # Never remove additional packages implicitly: inspect the package manager's own plan.
    if QMessageBox.question(self,"Удаление","Удалить "+a["name"]+"? Сначала будет проверен безопасный план удаления.")!=QMessageBox.Yes:return
    def planned(code,out,err):
     names=[line.split()[1].split(":")[0] for line in out.splitlines() if line.startswith("Remv ") and len(line.split())>1]
     if code!=0 or not names or any(x!=v for x in names):
      QMessageBox.warning(self,"Удаление","Удаление затрагивает дополнительные пакеты или план недоступен. Используйте системный менеджер пакетов для просмотра плана.");return
     self.transaction("Удаление "+a["name"],["pkcon","--plain","--noninteractive","remove",v])
    self.run("plan",["apt-get","-s","remove",v],planned);return
   if QMessageBox.question(self,"Установка","Установить "+a["name"]+" из системного репозитория? Может потребоваться системный пароль.")!=QMessageBox.Yes:return
   self.transaction("Установка "+a["name"],["pkcon","--plain","--noninteractive","install",v])
  else:
   if not FLAT_ID.fullmatch(v):return
   if not self.flathub and not remove:self.enable_flathub();return
   if QMessageBox.question(self,"Flathub",("Удалить " if remove else "Установить ")+a["name"]+" для текущего пользователя?")!=QMessageBox.Yes:return
   args=["flatpak","--user","uninstall","--noninteractive",v] if remove else ["flatpak","--user","install","--noninteractive","flathub",v]
   self.transaction(("Удаление " if remove else "Установка ")+a["name"],args)
 def refresh_flat(self):
  if not self.flathub:self.enable_flathub();return
  self.transaction("Обновление каталога Flathub",["flatpak","--user","update","--appstream","flathub"],lambda code:self.reload_catalog() if code==0 else None)
 def reload_catalog(self):
  self.catalog_loaded=False;self.load_flat_catalog()
 def update_flat(self):
  if QMessageBox.question(self,"Обновления","Обновить все Flatpak приложения текущего пользователя?")!=QMessageBox.Yes:return
  self.transaction("Обновление Flatpak",["flatpak","--user","update","--noninteractive"])
 def check_updates(self):
  self.transaction("Проверка обновлений",["pkcon","--plain","refresh"],lambda code:self.show_updates() if code==0 else None)
 def show_updates(self):
  def done(code,out,err):
   self.details.setPlainText(out+err);self.details.show();self.status.setText("Список обновлений в подробностях." if code==0 else "Проверка обновлений завершилась с ошибкой.")
  self.run("updates",["pkcon","--plain","get-updates"],done)
 def closeEvent(self,event):
  if self.busy:
   QMessageBox.information(self,"Curto Store","Дождитесь завершения операции менеджера пакетов.");event.ignore()
  else:event.accept()

def main():
 app=QApplication(sys.argv)
 test="--self-test" in sys.argv
 w=Store(test)
 if test:
  w.apt_known={x[1] for x in APPS if x[1]};w.loaded_apt=True
  assert any(x["name"]=="Blender" for x in w.items("Графика","blender",0))
  assert len(w.items("Игры","",0))>3
  assert len(w.items("Curto","",0))==8
  w.show();app.processEvents();w.render();app.processEvents()
  assert w.grab().save("/tmp/curto-store-preview.png")
  print("CURTO_STORE_UI_OK");return 0
 w.show();return app.exec_()
if __name__=="__main__":sys.exit(main())
