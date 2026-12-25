#!/usr/bin/python3
import sys, os, re, json, shutil, subprocess
from pathlib import Path
from urllib.parse import urlencode
from PyQt5.QtCore import Qt, QProcess, QProcessEnvironment, QUrl, QTimer
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QPushButton,QLineEdit,QTextEdit,QComboBox,QVBoxLayout,QHBoxLayout,QListWidget,QStackedWidget,QMessageBox,QFrame,QCheckBox)
REPO="vanyapepei920-sudo/Curto-OS"
BASE="https://github.com/"+REPO
API="https://api.github.com/repos/"+REPO+"/releases?per_page=30"
VERSION=Path("/usr/share/curto-center/version").read_text().strip() if Path("/usr/share/curto-center/version").exists() else "0.2.1"

def openurl(url):
    return QDesktopServices.openUrl(QUrl(url))

def version(v):
    m=re.match(r"^liquid-(\d+(?:\.\d+){1,2})(?:-|$)",v)
    if not m:return None
    vals=tuple(map(int,m.group(1).split(".")))
    return vals+(0,)*(3-len(vals))

def current():
    a=tuple(map(int,VERSION.split(".")));return a+(0,)*(3-len(a))

def latest(data):
    items=[]
    for r in data if isinstance(data,list) else []:
        if r.get("draft"):continue
        v=version(r.get("tag_name",""))
        u=r.get("html_url","")
        if v and u.startswith(BASE+"/releases/tag/"):items.append((v,u))
    return max(items,default=(None,None))

class Center(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Curto Settings")
        self.resize(960,600)
        self.setMinimumSize(720,520)
        self.setStyleSheet("""
        QWidget {background:#11223a;color:#e8f4ff;font-size:15px;}
        QListWidget {background:#1b344d;border:1px solid #5080a4;border-radius:20px;padding:12px;outline:0;}
        QListWidget::item {padding:15px;border-radius:10px;}
        QListWidget::item:selected {background:#376b98;color:white;}
        QFrame#panel {background:#1b344d;border:1px solid #577f9f;border-radius:20px;}
        QLabel {background:transparent;}
        QLineEdit,QTextEdit,QComboBox {background:#10263e;border:1px solid #4d779c;border-radius:10px;padding:9px;}
        QPushButton {background:#315c85;border:1px solid #74a5ca;border-radius:11px;padding:11px;}
        QPushButton:hover {background:#4379a8;} QPushButton:disabled {color:#8aa0b3;}
        """)
        root=QHBoxLayout(self);root.setContentsMargins(22,22,22,22);root.setSpacing(18)
        nav=QListWidget();nav.setFixedWidth(205)
        nav.addItems(["Поддержка","Обновления","Учётные записи"])
        root.addWidget(nav)
        self.stack=QStackedWidget();root.addWidget(self.stack,1)
        self.jobs={}
        self.release_url=None
        self.github_user=None
        self.login_process=None
        self.device_code=None
        self.support=self.page("Поддержка Curto","Заявки и безопасные сеансы помощи.")
        self.issue_status=QLabel("Заполните заявку. Сообщение будет опубликовано в GitHub Issues.");self.issue_status.setWordWrap(True)
        self.topic=QLineEdit();self.topic.setPlaceholderText("Краткое название проблемы")
        self.category=QComboBox();self.category.addItems(["Техническая проблема","Установка","Обновление","Удалённая помощь","Другое"])
        self.description=QTextEdit();self.description.setPlaceholderText("Опишите проблему и что уже пробовали. Не указывайте пароли, ключи или личные данные.");self.description.setMaximumHeight(130)
        self.send=QPushButton("Запросить помощь");self.send.clicked.connect(self.send_issue)
        for w in [self.topic,self.category,self.description,self.send,self.issue_status]:self.support.addWidget(w)
        remote=QPushButton("Открыть сеанс удалённой помощи");remote.clicked.connect(self.remote)
        self.support.addWidget(remote)
        self.support.addWidget(self.info("Для удалённого управления требуется согласие владельца, одноразовое приглашение и доступная сеть. Выключенный компьютер не принимает соединения."))
        self.support.addStretch()
        self.updates=self.page("Обновление системы","Curto OS Liquid "+VERSION)
        self.update_status=self.info("Проверка обновлений Curto ещё не выполнена.")
        self.updates.addWidget(self.update_status)
        self.check=QPushButton("Проверить обновления Curto");self.check.clicked.connect(self.check_release);self.updates.addWidget(self.check)
        self.release=QPushButton("Открыть новую версию");self.release.setEnabled(False);self.release.clicked.connect(lambda:openurl(self.release_url) if self.release_url else None);self.updates.addWidget(self.release)
        self.updates.addWidget(self.info("Обновления безопасности Ubuntu устанавливаются автоматически. Остальные пакеты, ядро, драйверы и приложения доступны через системные репозитории. Для обновлений самого Curto проверяются опубликованные версии; установка пакета требует подтверждения."))
        discover=QPushButton("Обновления Ubuntu и приложений");discover.clicked.connect(lambda:self.launch(["plasma-discover","--mode","Update"]));self.updates.addWidget(discover)
        refresh=QPushButton("Обновить список системных пакетов");refresh.clicked.connect(lambda:self.admin_task("refresh"));self.updates.addWidget(refresh)
        self.updates.addStretch()
        self.accounts=self.page("Учётные записи","Локальный пользователь и GitHub.")
        self.account_status=self.info("GitHub: статус не проверен.")
        self.accounts.addWidget(self.account_status)
        self.login=QPushButton("Привязать GitHub");self.login.clicked.connect(self.login_gui);self.accounts.addWidget(self.login)
        self.login_info=self.info("Вход выполняется в браузере, без команд в терминале.")
        self.accounts.addWidget(self.login_info)
        self.cancel_login=QPushButton("Отменить вход");self.cancel_login.setEnabled(False);self.cancel_login.clicked.connect(self.stop_login);self.accounts.addWidget(self.cancel_login)
        self.refresh=QPushButton("Проверить привязку");self.refresh.clicked.connect(self.check_account);self.accounts.addWidget(self.refresh)
        logout=QPushButton("Отвязать GitHub");logout.clicked.connect(self.logout);self.accounts.addWidget(logout)
        local=QPushButton("Локальная учётная запись");local.clicked.connect(lambda:self.launch([shutil.which("systemsettings5") or "systemsettings","kcm_users"]));self.accounts.addWidget(local)
        admin=QPushButton("Запросить права администратора");admin.clicked.connect(lambda:self.admin_task("check"));self.accounts.addWidget(admin)
        self.accounts.addWidget(self.info("Авторизация GitHub выполняется через GitHub CLI. Приложение Curto не запрашивает и не сохраняет пароль GitHub. Административные действия подтверждаются системным паролем владельца."))
        self.accounts.addStretch()
        nav.currentRowChanged.connect(self.stack.setCurrentIndex);nav.setCurrentRow(0)
    def info(self,text):
        l=QLabel(text);l.setWordWrap(True);return l
    def page(self,title,subtitle):
        frame=QFrame();frame.setObjectName("panel");layout=QVBoxLayout(frame);layout.setContentsMargins(23,23,23,23);layout.setSpacing(13)
        heading=QLabel(title);heading.setStyleSheet("font-size:29px;font-weight:600");layout.addWidget(heading);layout.addWidget(self.info(subtitle));self.stack.addWidget(frame);return layout
    def launch(self,args):
        if not shutil.which(args[0]):QMessageBox.warning(self,"Недоступно","Не установлено: "+args[0]);return
        try:subprocess.Popen(args,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except OSError as e:QMessageBox.warning(self,"Ошибка",str(e))
    def run(self,key,args,callback):
        if key in self.jobs:return
        p=QProcess(self);self.jobs[key]=p
        env=QProcessEnvironment.systemEnvironment();env.insert("GH_PROMPT_DISABLED","1");p.setProcessEnvironment(env)
        def done(code,status):
            if key not in self.jobs:return
            out=bytes(p.readAllStandardOutput()).decode("utf-8","replace").strip()
            self.jobs.pop(key,None);p.deleteLater();callback(code,out)
        p.finished.connect(done)
        p.errorOccurred.connect(lambda error:done(127,0) if error==QProcess.FailedToStart else None)
        p.start(args[0],args[1:])
    def check_account(self):
        self.refresh.setEnabled(False)
        def done(code,out):
            self.refresh.setEnabled(True)
            self.github_user=out if code==0 and re.fullmatch(r"[A-Za-z0-9-]+",out) else None
            self.account_status.setText("GitHub: "+self.github_user if self.github_user else "GitHub: не привязан. Войдите через кнопку выше.")
        self.run("account",["gh","api","--hostname","github.com","user","--jq",".login"],done)
    def logout(self):
        if not self.github_user:
            self.check_account();return
        if QMessageBox.question(self,"Отвязать GitHub","Выйти из GitHub на этом компьютере?")==QMessageBox.Yes:
            def done(code,out):
                self.login_info.setText("Аккаунт отвязан." if code==0 else "Не удалось отвязать аккаунт. Проверьте подключение.")
                self.check_account()
            self.run("logout",["gh","auth","logout","--hostname","github.com","--user",self.github_user],done)
    def login_gui(self):
        if self.login_process is not None:return
        self.login.setEnabled(False);self.cancel_login.setEnabled(True)
        self.login_info.setText("Подготавливаем вход через GitHub…")
        self.device_code=None;self.login_buffer=""
        p=QProcess(self);self.login_process=p
        p.setProcessChannelMode(QProcess.MergedChannels)
        env=QProcessEnvironment.systemEnvironment();env.remove("GH_PROMPT_DISABLED")
        p.setProcessEnvironment(env)
        def output():
            self.login_buffer=(self.login_buffer+bytes(p.readAllStandardOutput()).decode("utf-8","replace"))[-2048:]
            m=re.search(r"\b[A-Z0-9]{4}-[A-Z0-9]{4}\b",self.login_buffer)
            if m and not self.device_code:
                self.device_code=m.group(0)
                QApplication.clipboard().setText(self.device_code)
                self.login_info.setText("Код входа скопирован: "+self.device_code+". Вставьте его на странице GitHub и подтвердите доступ.")
                openurl("https://github.com/login/device")
            if "Press Enter" in self.login_buffer and not getattr(p,"curto_enter",False):
                p.curto_enter=True;p.write(b"\n")
        def done(code,status):
            if self.login_process is not p:return
            output();self.login_process=None;p.deleteLater()
            self.login.setEnabled(True);self.cancel_login.setEnabled(False)
            if self.device_code and QApplication.clipboard().text()==self.device_code:QApplication.clipboard().clear()
            self.device_code=None;self.login_buffer=""
            self.login_info.setText("Вход завершён." if code==0 else "Вход отменён или не удался. Попробуйте ещё раз. Заявки также можно отправлять через браузер.")
            self.check_account()
        p.readyReadStandardOutput.connect(output)
        p.finished.connect(done)
        p.errorOccurred.connect(lambda error:done(127,0) if error==QProcess.FailedToStart else None)
        p.start("gh",["auth","login","--hostname","github.com","--web","--git-protocol","https"])
    def stop_login(self):
        if self.login_process:self.login_process.kill()
    def admin_task(self,action):
        if action not in ("check","refresh"):return
        if "admin" in self.jobs:return
        if action=="refresh":self.update_status.setText("Ожидаем подтверждение администратора и обновляем список пакетов…")
        def done(code,out):
            if action=="refresh":
                self.update_status.setText("Список системных пакетов обновлён." if code==0 else "Обновление не завершено. Проверьте сеть и повторите.")
            else:
                QMessageBox.information(self,"Административные права","Пароль принят. Права подтверждены только для этой операции." if code==0 else "Действие отменено или пароль не принят.")
        self.run("admin",["pkexec","/usr/libexec/curto-admin",action],done)
    def send_issue(self):
        topic=self.topic.text().strip();desc=self.description.toPlainText().strip()
        if not topic or not desc:QMessageBox.warning(self,"Заявка","Введите название и описание.");return
        if len(topic)>180 or len(desc)>10000:QMessageBox.warning(self,"Заявка","Название до 180 символов, описание до 10000.");return
        if QMessageBox.question(self,"Публичная заявка","Заявка станет публичной в GitHub Issues. Проверьте, что в тексте нет паролей, ключей, адресов и личных данных. Отправить?")!=QMessageBox.Yes:return
        title="[Support] "+topic
        body="Curto OS Liquid "+VERSION+"\nКатегория: "+self.category.currentText()+"\n\n"+desc
        self.send.setEnabled(False);self.issue_status.setText("Проверяем авторизацию GitHub…")
        def auth(code,out):
            if code!=0:
                self.send.setEnabled(True);self.issue_status.setText("Войдите в GitHub в браузере и подтвердите отправку заявки.")
                openurl(BASE+"/issues/new?"+urlencode({"title":title,"body":body}));return
            self.issue_status.setText("Отправляем заявку…")
            def posted(code,out):
                self.send.setEnabled(True)
                if code==0 and out.startswith(BASE+"/issues/"):
                    self.issue_status.setText("Заявка отправлена: "+out);openurl(out)
                else:self.issue_status.setText("Не удалось подтвердить отправку. Проверьте Issues перед повтором, чтобы не создать дубликат.")
            self.run("send",["gh","issue","create","--repo",REPO,"--title",title,"--body",body],posted)
        self.run("auth",["gh","auth","status","--hostname","github.com"],auth)
    def remote(self):
        if QMessageBox.question(self,"Удалённая помощь","Открыть KDE Desktop Sharing? Разрешайте только ожидаемое подключение. Не включайте доступ без подтверждения, не публикуйте код и завершите сеанс после помощи.")==QMessageBox.Yes:
            self.launch(["krfb"])
    def check_release(self):
        self.check.setEnabled(False);self.release.setEnabled(False)
        self.update_status.setText("Проверяем опубликованные версии…")
        def done(code,out):
            self.check.setEnabled(True)
            try:
                if code!=0:raise ValueError()
                v,u=latest(json.loads(out))
                if v and v>current():
                    self.release_url=u;self.release.setEnabled(True);self.update_status.setText("Доступна версия "+".".join(map(str,v))+".")
                else:self.update_status.setText("Новых опубликованных версий Curto не найдено.")
            except (ValueError,TypeError):self.update_status.setText("Не удалось проверить обновления. Проверьте интернет и повторите.")
        self.run("release",["curl","--fail","--silent","--show-error","--max-time","20",API],done)

def main():
    app=QApplication(sys.argv)
    if "--self-test" in sys.argv:
        w=Center();assert w.stack.count()==3
        assert version("liquid-0.2.1-123-1")== (0,2,1)
        assert version("curto-0.5")==None
        print("CURTO_CENTER_OK");return 0
    if "--check-only" in sys.argv:
        try:
            d=subprocess.run(["curl","--fail","--silent","--max-time","15",API],capture_output=True,check=True)
            v,u=latest(json.loads(d.stdout))
            if v and v>current():subprocess.run(["notify-send","Curto OS: доступно обновление","Откройте настройки Curto → Обновления."],check=False)
        except (OSError,ValueError,subprocess.SubprocessError):pass
        return 0
    w=Center();w.show()
    if "--updates" in sys.argv:w.stack.setCurrentIndex(1)
    QTimer.singleShot(500,w.check_account)
    QTimer.singleShot(800,w.check_release)
    return app.exec_()
if __name__=="__main__":sys.exit(main())
