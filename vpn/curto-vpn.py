#!/usr/bin/python3
import sys,os,json,tempfile,subprocess,socket,fcntl,uuid,time
from pathlib import Path
from PyQt5.QtCore import Qt,QProcess,QProcessEnvironment,QThread,pyqtSignal,QTimer
from PyQt5.QtWidgets import QApplication,QWidget,QLabel,QPushButton,QListWidget,QHBoxLayout,QVBoxLayout,QFrame,QPlainTextEdit,QFileDialog,QInputDialog,QMessageBox
sys.path.insert(0,"/usr/lib/curto-vpn")
from profiles import parse_text,fetch_subscription,configuration,ProfileError
CORE="/usr/lib/curto-vpn/xray"
class Worker(QThread):
    result=pyqtSignal(object);error=pyqtSignal(str)
    def __init__(self,fn):super().__init__();self.fn=fn
    def run(self):
        try:self.result.emit(self.fn())
        except Exception as e:self.error.emit(str(e) if isinstance(e,ProfileError) else "Операция не удалась. Проверьте конфигурацию или сеть.")
def nm(*args):
    p=subprocess.run(["nmcli",*args],capture_output=True,text=True,timeout=45)
    if p.returncode:raise ProfileError("NetworkManager не выполнил запрос. Проверьте права, пароль и настройки подключения.")
    return p.stdout
def import_nm(path):
    before=set(nm("-t","-f","UUID","connection","show").splitlines())
    kind="wireguard" if path.lower().endswith(".conf") else "openvpn"
    nm("connection","import","type",kind,"file",path)
    after=set(nm("-t","-f","UUID","connection","show").splitlines())
    ids=after-before
    if len(ids)!=1:raise ProfileError("Профиль импортирован, но не удалось определить его ID. Откройте настройки сети.")
    ident=next(iter(ids));uuid.UUID(ident)
    try:nm("connection","modify","uuid",ident,"connection.autoconnect","no")
    except ProfileError:pass
    return [{"name":Path(path).stem,"kind":"nm","uuid":ident,"protocol":kind}]
class Window(QWidget):
    def __init__(self,test=False):
        super().__init__();self.test=test;self.worker=None;self.active=None;self.connecting=False
        self.setWindowTitle("Curto VPN");self.resize(860,610);self.setMinimumSize(680,480)
        self.setObjectName("root");self.setStyleSheet("""
        QWidget#root{background:#0b1120;color:#e9f4ff;} QWidget{color:#e9f4ff;font-size:14px;}
        QFrame#glass{background:#17253b;border:1px solid #3b5676;border-radius:20px;}
        QLabel#brand{font-size:26px;font-weight:700;color:#9beaff;} QLabel#state{font-size:22px;font-weight:600;}
        QLabel#muted{color:#a7bfdb;} QPushButton{padding:10px 16px;border:1px solid #57789d;border-radius:10px;background:#233951;color:white;}
        QPushButton:hover{background:#345473;} QPushButton#connect{background:#79e0f6;color:#0b2233;font-weight:700;}
        QPushButton:disabled{background:#222d40;color:#7a8aa0;} QListWidget{background:#101a2d;border:1px solid #34516f;border-radius:12px;padding:5px;}
        QListWidget::item{padding:12px;border-radius:8px;} QListWidget::item:selected{background:#315c7c;}
        """)
        root=QVBoxLayout(self);root.setContentsMargins(22,22,22,22);root.setSpacing(14)
        top=QHBoxLayout();brand=QLabel("Curto VPN");brand.setObjectName("brand");top.addWidget(brand);top.addStretch()
        for title,fn in [("Импорт ссылки",self.import_link),("Из файла",self.import_file),("Подписка",self.subscription)]:
            b=QPushButton(title);b.clicked.connect(fn);top.addWidget(b)
        root.addLayout(top)
        content=QHBoxLayout();content.setSpacing(14)
        left=QFrame();left.setObjectName("glass");l=QVBoxLayout(left);l.addWidget(QLabel("Мои подключения"))
        self.list=QListWidget();l.addWidget(self.list,1);self.list.currentRowChanged.connect(self.selection)
        remove=QPushButton("Удалить профиль из Curto");remove.clicked.connect(self.remove);l.addWidget(remove);content.addWidget(left,1)
        right=QFrame();right.setObjectName("glass");r=QVBoxLayout(right);r.setSpacing(14)
        self.state=QLabel("Не подключено");self.state.setObjectName("state");self.state.setWordWrap(True);r.addWidget(self.state)
        self.detail=QLabel("Добавьте конфигурацию или подписку вашего VPN-провайдера.");self.detail.setObjectName("muted");self.detail.setWordWrap(True);r.addWidget(self.detail)
        self.connect_button=QPushButton("Подключить");self.connect_button.setObjectName("connect");self.connect_button.clicked.connect(self.toggle);r.addWidget(self.connect_button)
        self.check_button=QPushButton("Проверить интернет через подключение");self.check_button.clicked.connect(self.check);r.addWidget(self.check_button)
        self.copy=QPushButton("Скопировать адрес SOCKS5");self.copy.clicked.connect(lambda:QApplication.clipboard().setText("socks5h://127.0.0.1:10808"));r.addWidget(self.copy)
        self.info=QLabel("Xray: SOCKS5 127.0.0.1:10808 и HTTP 127.0.0.1:10809. Настройте прокси в нужных приложениях.\n\nWireGuard / OpenVPN: системное подключение через NetworkManager, маршрутизация определяется профилем.");self.info.setWordWrap(True);self.info.setObjectName("muted");r.addWidget(self.info);r.addStretch()
        content.addWidget(right,1);root.addLayout(content,1)
        self.status=QLabel("Профили хранятся локально. Curto не предоставляет собственные VPN-серверы.");self.status.setWordWrap(True);root.addWidget(self.status)
        if test:self.profiles=[]
        else:
            self.data=Path.home()/".config"/"curto-vpn";self.data.mkdir(mode=0o700,parents=True,exist_ok=True);self.data.chmod(0o700)
            self.lock=open(self.data/"lock","a");fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.path=self.data/"profiles.json"
            try:self.profiles=json.loads(self.path.read_text()) if self.path.is_file() else []
            except Exception:self.profiles=[];self.status.setText("Не удалось прочитать сохранённые профили.")
        self.run_dir=tempfile.TemporaryDirectory(prefix="curto-vpn-");self.proc=QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels);self.proc.readyReadStandardOutput.connect(lambda:self.proc.readAllStandardOutput())
        self.proc.finished.connect(self.ended);self.proc.errorOccurred.connect(self.process_error)
        self.refresh()
    def save(self):
        if self.test:return
        fd,tmp=tempfile.mkstemp(dir=self.data,prefix=".profiles-")
        with os.fdopen(fd,"w") as f:json.dump(self.profiles,f,ensure_ascii=False)
        os.replace(tmp,self.path)
    def refresh(self):
        self.list.clear()
        for p in self.profiles:self.list.addItem(p["name"]+" · "+(p["outbound"]["protocol"].upper() if p["kind"]=="xray" else p["protocol"].upper()))
        if self.profiles:self.list.setCurrentRow(0)
        self.selection()
    def selection(self,*_):
        i=self.list.currentRow();p=self.profiles[i] if 0<=i<len(self.profiles) else None
        self.connect_button.setEnabled(bool((p or self.active) and not self.connecting and not self.worker))
        self.check_button.setEnabled(bool(self.active and not self.worker));self.copy.setEnabled(bool(self.active and self.active["kind"]=="xray"))
        if p and not self.active:self.detail.setText("Режим: "+("Xray · локальный прокси" if p["kind"]=="xray" else "VPN · системная сеть"))
    def task(self,fn,done):
        if self.worker:return
        w=Worker(fn);self.worker=w;self.selection()
        w.result.connect(done);w.error.connect(lambda message:self.status.setText(message))
        w.finished.connect(self.task_finished);w.start()
    def task_finished(self):
        w=self.worker;self.worker=None
        if w:w.deleteLater()
        self.selection()
    def added(self,items):
        self.profiles.extend(items);self.save();self.refresh();self.status.setText("Добавлено профилей: "+str(len(items)))
    def import_link(self):
        value,ok=QInputDialog.getMultiLineText(self,"Импорт","Вставьте VLESS, VMess, Trojan, SS, SOCKS или JSON:")
        if ok:
            try:self.added(parse_text(value))
            except Exception as e:self.status.setText(str(e) if isinstance(e,ProfileError) else "Не удалось разобрать профиль.")
    def import_file(self):
        path,_=QFileDialog.getOpenFileName(self,"Импорт профиля","","Профили (*.json *.txt *.conf *.ovpn);;Все файлы (*)")
        if not path:return
        if path.lower().endswith((".conf",".ovpn")):
            if QMessageBox.question(self,"Системная сеть","Импортировать профиль VPN в NetworkManager?")!=QMessageBox.Yes:return
            self.task(lambda:import_nm(path),self.added)
        else:
            try:
                if Path(path).stat().st_size>2*1024*1024:raise ProfileError("Файл слишком большой")
                self.added(parse_text(Path(path).read_text()))
            except Exception as e:self.status.setText(str(e) if isinstance(e,ProfileError) else "Не удалось открыть профиль.")
    def subscription(self):
        value,ok=QInputDialog.getText(self,"Подписка","Введите обычную HTTPS-ссылку провайдера (не happ://crypto):")
        if ok and value:self.status.setText("Загрузка подписки…");self.task(lambda:fetch_subscription(value.strip()),self.added)
    def remove(self):
        i=self.list.currentRow()
        if not 0<=i<len(self.profiles) or self.profiles[i]==self.active:return
        del self.profiles[i];self.save();self.refresh()
    def toggle(self):
        if self.active:
            if self.active["kind"]=="xray":self.proc.terminate();self.status.setText("Отключение…");return
            p=self.active;self.task(lambda:nm("--wait","30","connection","down","uuid",p["uuid"]),lambda _:self.disconnected());return
        i=self.list.currentRow()
        if not 0<=i<len(self.profiles):return
        p=self.profiles[i]
        if p["kind"]=="nm":
            self.status.setText("Подключение NetworkManager…");self.task(lambda:nm("--wait","30","connection","up","uuid",p["uuid"]),lambda _:self.connected(p));return
        if not Path(CORE).is_file():self.status.setText("Движок Xray отсутствует. Переустановите curto-vpn.");return
        for port in (10808,10809):
            with socket.socket() as sock:
                try:sock.bind(("127.0.0.1",port))
                except OSError:self.status.setText("Локальный порт занят. Закройте другое прокси-приложение.");return
        path=Path(self.run_dir.name)/"config.json";path.write_text(json.dumps(configuration(p)));path.chmod(0o600)
        self.connecting=True;self.selection();self.status.setText("Проверка конфигурации Xray…")
        def validate():
            try:
                x=subprocess.run([CORE,"run","-test","-config",str(path)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=12,env={**os.environ,"XRAY_LOCATION_ASSET":"/usr/lib/curto-vpn"})
                return x.returncode==0
            except Exception:return False
        def start(ok):
            if not ok:self.connecting=False;self.status.setText("Xray отклонил конфигурацию. Проверьте протокол и параметры.");self.selection();return
            self.pending=p;env=QProcessEnvironment.systemEnvironment();env.insert("XRAY_LOCATION_ASSET","/usr/lib/curto-vpn");self.proc.setProcessEnvironment(env)
            self.proc.start(CORE,["run","-config",str(path)]);self.deadline=time.monotonic()+8;QTimer.singleShot(200,self.ready)
        self.task(validate,start)
    def ready(self):
        if self.proc.state()==QProcess.NotRunning:self.connecting=False;self.selection();return
        try:
            with socket.create_connection(("127.0.0.1",10808),timeout=.2):pass
        except OSError:
            if time.monotonic()<self.deadline:QTimer.singleShot(250,self.ready);return
            self.proc.kill();self.status.setText("Xray не открыл локальный порт.");self.connecting=False;self.selection();return
        self.connecting=False;self.connected(self.pending);self.status.setText("Локальный прокси запущен. Для проверки сервера нажмите «Проверить интернет».")
    def connected(self,p):
        self.active=p;self.state.setText("Прокси запущен" if p["kind"]=="xray" else "VPN подключён");self.detail.setText(p["name"]);self.connect_button.setText("Отключить");self.status.setText("Подключение активно");self.selection()
    def disconnected(self):
        self.active=None;self.connecting=False;self.state.setText("Не подключено");self.connect_button.setText("Подключить");self.status.setText("Отключено");self.selection()
    def ended(self,*_):self.disconnected()
    def process_error(self,*_):self.disconnected();self.status.setText("Не удалось запустить Xray.")
    def check(self):
        if not self.active:return
        args=["curl","-q","--fail","--silent","--show-error","--max-time","15","--noproxy",""]
        if self.active["kind"]=="xray":args+=["--proxy","socks5h://127.0.0.1:10808"]
        else:args+=["--proxy",""]
        args+=["https://api.ipify.org"]
        def run():
            from ipaddress import ip_address
            res=subprocess.run(args,capture_output=True,text=True,timeout=18)
            if res.returncode:raise ProfileError("Проверка соединения не прошла. Проверьте сервер и сеть.")
            return str(ip_address(res.stdout.strip()))
        self.status.setText("Проверка через api.ipify.org…");self.task(run,lambda ip:self.status.setText("Интернет доступен. Внешний IP: "+ip))
    def closeEvent(self,event):
        if self.worker or self.connecting:event.ignore();return
        if self.active and self.active["kind"]=="nm":
            QMessageBox.information(self,"Curto VPN","Сначала отключите системный VPN кнопкой «Отключить».");event.ignore();return
        if self.proc.state()!=QProcess.NotRunning:self.proc.terminate();self.proc.waitForFinished(1500)
        if self.proc.state()!=QProcess.NotRunning:self.proc.kill();self.proc.waitForFinished(1000)
        self.run_dir.cleanup();event.accept()
def main():
    app=QApplication(sys.argv);test="--self-test" in sys.argv
    try:w=Window(test)
    except BlockingIOError:QMessageBox.information(None,"Curto VPN","Приложение уже запущено.");return 1
    w.show()
    if test:
        app.processEvents();assert w.grab().save("/tmp/curto-vpn-preview.png");print("CURTO_VPN_UI_OK");return 0
    return app.exec_()
if __name__=="__main__":sys.exit(main())
