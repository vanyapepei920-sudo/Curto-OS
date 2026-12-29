#!/usr/bin/python3
"""Curto: own desktop surface, dock and launcher; Openbox supplies WM."""
import os,sys,shutil,configparser
from pathlib import Path
from PyQt5.QtCore import Qt,QTimer,QProcess,QDateTime,QSize
from PyQt5.QtGui import QIcon,QPixmap,QPainter,QLinearGradient,QColor
from PyQt5.QtWidgets import QApplication,QWidget,QLabel,QPushButton,QHBoxLayout,QVBoxLayout,QGridLayout,QFrame,QDialog,QLineEdit,QListWidget,QListWidgetItem,QListView,QScrollArea,QMenu,QMessageBox
STYLE="""
QWidget{color:#eaf8ff;font-family:'DejaVu Sans',sans-serif;font-size:13px;}
QFrame#dock,QDialog{background:#14253b;border:1px solid #486b8b;border-radius:16px;}
QFrame#tile{background:#203b56;border:1px solid #4d7193;border-radius:13px;}
QLabel#brand{color:#9df2ff;font-weight:700;font-size:19px;}
QLabel#muted{color:#adcae0;} QPushButton{background:#263e58;border:1px solid #4e6f8e;border-radius:10px;padding:8px 11px;}
QPushButton:hover{background:#37627f;} QPushButton:pressed{background:#65d9ee;color:#082037;}
QPushButton#primary{background:#8ce4ef;color:#0a2335;font-weight:700;border:1px solid #b2f6ff;}
QPushButton#desktopIcon{background:#17334b;border:1px solid #53718b;border-radius:13px;padding:10px 8px;text-align:left;}
QLineEdit,QListWidget{background:#0d192b;border:1px solid #426383;border-radius:11px;padding:8px;} QListWidget::item{padding:8px;border-radius:13px;border:1px solid transparent;} QListWidget::item:hover{background:#253e56;border-color:#446c8e;} QListWidget::item:selected{background:#325775;border-color:#70d7e8;}
QScrollArea{background:transparent;border:0;} QScrollArea>QWidget>QWidget{background:transparent;} QMenu{background:#172a41;border:1px solid #4e6d8d;} QMenu::item{padding:9px 16px;} QMenu::item:selected{background:#315c7b;}
QMessageBox{background:#17283e;}
"""
PINNED=[
 ("Файлы","system-file-manager",["xdg-open",str(Path.home())]),
 ("Магазин","system-software-install",["curto-store"]),
 ("Настройки","preferences-system",["curto-center"]),
 ("Терминал","utilities-terminal",["x-terminal-emulator"]),
 ("VPN","network-vpn",["curto-vpn"]),
 ("Диагностика","utilities-system-monitor",["curto-repair"]),
]
def launch(args):
    if not shutil.which(args[0]):
        QMessageBox.warning(None,"Curto","Приложение не установлено.");return
    QProcess.startDetached(args[0],args[1:])
def app_entries():
    dirs=[Path(os.environ.get("XDG_DATA_HOME",str(Path.home()/".local/share")))]
    dirs.extend(Path(x) for x in os.environ.get("XDG_DATA_DIRS","/usr/local/share:/usr/share").split(":") if x)
    items=[];seen=set()
    for folder in dirs:
        root=folder/"applications"
        if not root.is_dir():continue
        for p in sorted(root.rglob("*.desktop")):
            ident=str(p.relative_to(root)).replace("/","-")
            if ident in seen:continue
            seen.add(ident)
            try:
                parser=configparser.ConfigParser(interpolation=None,strict=False);parser.read(p,encoding="utf-8")
                d=parser["Desktop Entry"]
                if d.get("Type")!="Application" or d.getboolean("Hidden",False) or d.getboolean("NoDisplay",False):continue
                if d.get("OnlyShowIn") and "Curto" not in d["OnlyShowIn"].split(";"):continue
                if "Curto" in d.get("NotShowIn","").split(";"):continue
                if d.get("TryExec") and not shutil.which(d["TryExec"]):continue
                name=d.get("Name[ru]",d.get("Name","")).strip()
                if not name or not (d.get("Exec") or d.getboolean("DBusActivatable",False)):continue
                items.append((name,d.get("Icon","application-x-executable"),str(p),d.get("GenericName","")))
            except (OSError,ValueError,KeyError,configparser.Error):continue
    return sorted(items,key=lambda x:x[0].casefold())
class X11:
    def __init__(self):
        from Xlib import display,X,Xatom,protocol
        self.d=display.Display();self.root=self.d.screen().root;self.X=X;self.Xatom=Xatom;self.protocol=protocol
    def atom(self,name):return self.d.intern_atom(name)
    def prop(self,w,name,kind=0):
        p=w.get_full_property(self.atom(name),kind)
        return p.value if p else []
    def window(self,ident):return self.d.create_resource_object("window",int(ident))
    def reserve(self,ident,screen,height):
        w=self.window(ident);g=screen.geometry();rootheight=self.root.get_geometry().height
        bottom=max(0,rootheight-(g.bottom()+1-height))
        w.change_property(self.atom("_NET_WM_STRUT"),self.Xatom.CARDINAL,32,[0,0,0,bottom])
        w.change_property(self.atom("_NET_WM_STRUT_PARTIAL"),self.Xatom.CARDINAL,32,[0,0,0,bottom,0,0,0,0,0,0,max(0,g.left()),max(0,g.right())])
        self.d.flush()
    def tasks(self):
        rows=[];active=self.prop(self.root,"_NET_ACTIVE_WINDOW",self.Xatom.WINDOW);active=int(active[0]) if len(active) else 0
        for wid in self.prop(self.root,"_NET_CLIENT_LIST",self.Xatom.WINDOW):
            try:
                w=self.window(wid);types=self.prop(w,"_NET_WM_WINDOW_TYPE",self.Xatom.ATOM);states=self.prop(w,"_NET_WM_STATE",self.Xatom.ATOM)
                if self.atom("_NET_WM_WINDOW_TYPE_DESKTOP") in types or self.atom("_NET_WM_WINDOW_TYPE_DOCK") in types or self.atom("_NET_WM_STATE_SKIP_TASKBAR") in states:continue
                name=self.prop(w,"_NET_WM_NAME",self.atom("UTF8_STRING"))
                name=bytes(name).decode("utf-8","replace") if len(name) else (w.get_wm_name() or "")
                if isinstance(name,bytes):name=name.decode("utf-8","replace")
                if name:rows.append((int(wid),str(name)[:160],int(wid)==active))
            except Exception:continue
        return rows
    def workspaces(self):
        n=self.prop(self.root,"_NET_NUMBER_OF_DESKTOPS",self.Xatom.CARDINAL);c=self.prop(self.root,"_NET_CURRENT_DESKTOP",self.Xatom.CARDINAL)
        return (max(1,int(n[0])) if len(n) else 1,int(c[0]) if len(c) else 0)
    def switch_workspace(self,index):
        count,_=self.workspaces()
        if not 0<=index<count:return
        e=self.protocol.event.ClientMessage(window=self.root.id,client_type=self.atom("_NET_CURRENT_DESKTOP"),data=(32,[index,self.X.CurrentTime,0,0,0]))
        self.root.send_event(e,event_mask=self.X.SubstructureRedirectMask|self.X.SubstructureNotifyMask);self.d.flush()
    def activate(self,ident):
        e=self.protocol.event.ClientMessage(window=ident,client_type=self.atom("_NET_ACTIVE_WINDOW"),data=(32,[2,self.X.CurrentTime,0,0,0]))
        self.root.send_event(e,event_mask=self.X.SubstructureRedirectMask|self.X.SubstructureNotifyMask);self.d.flush()
class Desktop(QWidget):
    def __init__(self,screen):
        super().__init__(None,Qt.Window|Qt.FramelessWindowHint|Qt.WindowStaysOnBottomHint)
        self.setAttribute(Qt.WA_X11NetWmWindowTypeDesktop);self.setWindowTitle("Curto")
        self.setGeometry(screen.geometry())
        l=QVBoxLayout(self);l.setContentsMargins(40,38,40,90);l.setSpacing(12)
        title=QLabel("Curto");title.setStyleSheet("font-size:38px;font-weight:700;color:#eafaff;");l.addWidget(title)
        line=QLabel("Рабочий стол · бета");line.setObjectName("muted");l.addWidget(line)
        g=QGridLayout();g.setSpacing(10)
        for i,(name,icon,args) in enumerate(PINNED):
            btn=QPushButton(QIcon.fromTheme(icon),name);btn.setObjectName("desktopIcon");btn.setIconSize(QSize(26,26));btn.setFixedSize(145,53);btn.clicked.connect(lambda _,a=args:launch(a));g.addWidget(btn,i//2,i%2)
        row=QHBoxLayout();row.addLayout(g);row.addStretch();l.addLayout(row);l.addStretch()
        self.wallpaper=QPixmap("/usr/share/backgrounds/curto-liquid.png")
    def paintEvent(self,event):
        p=QPainter(self)
        if not self.wallpaper.isNull():
            pix=self.wallpaper.scaled(self.size(),Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation);p.drawPixmap((self.width()-pix.width())//2,(self.height()-pix.height())//2,pix)
        else:
            g=QLinearGradient(0,0,self.width(),self.height());g.setColorAt(0,QColor("#092038"));g.setColorAt(.55,QColor("#19456b"));g.setColorAt(1,QColor("#20182f"));p.fillRect(self.rect(),g)
        p.end()
class Launcher(QDialog):
    def __init__(self,parent):
        super().__init__(parent,Qt.Window|Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint)
        self.setWindowTitle("Curto — Приложения");self.resize(510,530)
        l=QVBoxLayout(self);l.setContentsMargins(16,16,16,16);l.setSpacing(12)
        header=QHBoxLayout();title=QLabel("Приложения");title.setObjectName("brand");header.addWidget(title);header.addStretch();close=QPushButton("×");close.setFixedWidth(40);close.clicked.connect(self.hide);header.addWidget(close);l.addLayout(header)
        self.search=QLineEdit();self.search.setPlaceholderText("Поиск приложений");l.addWidget(self.search)
        self.list=QListWidget();self.list.setViewMode(QListView.IconMode);self.list.setResizeMode(QListView.Adjust);self.list.setMovement(QListView.Static);self.list.setWrapping(True);self.list.setWordWrap(True);self.list.setGridSize(QSize(112,92));self.list.setIconSize(QSize(40,40));self.list.setSpacing(3);l.addWidget(self.list,1)
        self.count=QLabel("");self.count.setObjectName("muted");l.addWidget(self.count)
        self.search.textChanged.connect(self.render);self.search.returnPressed.connect(self.open_selected);self.list.itemActivated.connect(lambda _:self.open_selected())
        self.entries=[]
    def refresh(self):
        self.entries=app_entries();self.search.clear();self.render("");self.search.setFocus()
    def render(self,q):
        self.list.clear()
        for name,icon,path,desc in self.entries:
            if q.casefold() not in (name+" "+desc+" "+Path(path).name).casefold():continue
            item=QListWidgetItem(QIcon.fromTheme(icon),name);item.setData(Qt.UserRole,path);self.list.addItem(item)
        self.count.setText("Приложений: "+str(self.list.count()))
        if self.list.count():self.list.setCurrentRow(0)
    def open_selected(self):
        item=self.list.currentItem()
        if item:self.hide();launch(["gio","launch",item.data(Qt.UserRole)])
class Dock(QWidget):
    def __init__(self,screen,x11=None):
        super().__init__(None,Qt.Window|Qt.FramelessWindowHint|Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_X11NetWmWindowTypeDock);self.setWindowTitle("Curto Dock");self.screen_ref=screen;self.x11=x11;self.last=[]
        self.setStyleSheet("QWidget#dock{background:#14253b;border-top:1px solid #5b7f9f;}");self.setObjectName("dock")
        l=QHBoxLayout(self);l.setContentsMargins(10,6,10,6);l.setSpacing(7)
        self.menu=QPushButton("◈  Curto");self.menu.setObjectName("primary");self.menu.clicked.connect(self.toggle_launcher);l.addWidget(self.menu)
        for name,icon,args in PINNED[:4]:
            btn=QPushButton(QIcon.fromTheme(icon),"");btn.setToolTip(name);btn.setIconSize(QSize(22,22));btn.setFixedWidth(40);btn.clicked.connect(lambda _,a=args:launch(a));l.addWidget(btn)
        self.task_scroll=QScrollArea();self.task_scroll.setWidgetResizable(True);self.task_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded);self.task_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        host=QWidget();self.tasks_layout=QHBoxLayout(host);self.tasks_layout.setContentsMargins(0,0,0,0);self.tasks_layout.setSpacing(5);self.task_scroll.setWidget(host);l.addWidget(self.task_scroll,1)
        self.workspace=QPushButton("1/1");self.workspace.setToolTip("Переключение рабочих столов");self.workspace.clicked.connect(self.workspace_menu);l.addWidget(self.workspace)
        net=QPushButton("Управление");net.clicked.connect(self.quick_menu);l.addWidget(net)
        self.clock=QLabel();self.clock.setAlignment(Qt.AlignCenter);l.addWidget(self.clock)
        power=QPushButton("⏻");power.clicked.connect(self.power_menu);l.addWidget(power)
        self.launcher=Launcher(self);self.reposition()
        self.timer=QTimer(self);self.timer.timeout.connect(self.tick);self.timer.start(900);self.tick()
    def reposition(self):
        g=self.screen_ref.geometry();self.setGeometry(g.x(),g.bottom()-55,g.width(),56)
        if self.x11:
            try:self.x11.reserve(self.winId(),self.screen_ref,56)
            except Exception:pass
    def toggle_launcher(self):
        if self.launcher.isVisible():self.launcher.hide();return
        self.launcher.refresh();g=self.screen_ref.geometry();self.launcher.move(g.x()+10,g.bottom()-self.launcher.height()-63);self.launcher.show();self.launcher.raise_();self.launcher.activateWindow()
    def tick(self):
        self.clock.setText(QDateTime.currentDateTime().toString("HH:mm"))
        if not self.x11:return
        try:
            count,current=self.x11.workspaces();self.workspace.setText(f"{current+1}/{count}")
            rows=self.x11.tasks()
        except Exception:return
        if rows==self.last:return
        self.last=rows
        while self.tasks_layout.count():
            item=self.tasks_layout.takeAt(0)
            if item.widget():item.widget().deleteLater()
        for wid,name,active in rows:
            btn=QPushButton(name[:22]+("…" if len(name)>22 else ""));btn.setToolTip(name);btn.setFixedWidth(130)
            if active:btn.setStyleSheet("background:#3d6c88;border-color:#94eaff;")
            btn.clicked.connect(lambda _,w=wid:self.x11.activate(w));self.tasks_layout.addWidget(btn)
        self.tasks_layout.addStretch()
    def workspace_menu(self):
        if not self.x11:return
        try:count,current=self.x11.workspaces()
        except Exception:return
        menu=QMenu(self)
        for i in range(count):
            a=menu.addAction("Рабочий стол "+str(i+1));a.setCheckable(True);a.setChecked(i==current)
            a.triggered.connect(lambda _,index=i:self.x11.switch_workspace(index))
        menu.exec_(self.workspace.mapToGlobal(self.workspace.rect().topLeft()))
    def quick_menu(self):
        m=QMenu(self)
        for name,args in (("Wi-Fi и сети",["nm-connection-editor"]),("Curto VPN",["curto-vpn"]),("Настройки системы",["curto-center"]),("Диагностика",["curto-repair"]),("Применить курсор Curto",["curto-cursor-apply"])):
            a=m.addAction(name);a.triggered.connect(lambda _,v=args:launch(v))
        m.exec_(self.mapToGlobal(self.rect().topRight()))
    def power_menu(self):
        m=QMenu(self)
        for title,action in (("Завершить сеанс","logout"),("Перезагрузить","reboot"),("Выключить","poweroff")):
            a=m.addAction(title);a.triggered.connect(lambda _,t=title,k=action:self.power_action(t,k))
        m.exec_(self.mapToGlobal(self.rect().topRight()))
    def power_action(self,title,action):
        if QMessageBox.question(self,"Curto",title+"?",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        if action=="logout":QApplication.instance().quit()
        else:launch(["systemctl",action])
def main():
    app=QApplication(sys.argv);app.setQuitOnLastWindowClosed(False);app.setStyleSheet(STYLE);app.setApplicationName("Curto")
    test="--self-test" in sys.argv
    screen=app.primaryScreen()
    if not screen:return 1
    try:x=None if test else X11()
    except Exception:QMessageBox.critical(None,"Curto","Требуется сеанс X11.");return 1
    desktop=Desktop(screen);dock=Dock(screen,x);desktop.show();desktop.lower();dock.show();dock.reposition()
    screen.geometryChanged.connect(lambda _: (desktop.setGeometry(screen.geometry()),dock.reposition()))
    if test:
        app.processEvents();dock.launcher.refresh();assert any("Curto" in row[0] for row in dock.launcher.entries);assert desktop.grab().save("/tmp/curto-shell-preview.png");assert dock.grab().save("/tmp/curto-dock-preview.png");dock.launcher.show();app.processEvents();assert dock.launcher.grab().save("/tmp/curto-launcher-preview.png");print("CURTO_SHELL_UI_OK");return 0
    return app.exec_()
if __name__=="__main__":sys.exit(main())
