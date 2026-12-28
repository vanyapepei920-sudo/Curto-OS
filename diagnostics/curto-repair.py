#!/usr/bin/python3
import sys
from PyQt5.QtCore import QProcess
from PyQt5.QtWidgets import QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QFrame,QPlainTextEdit,QMessageBox
ACTIONS=[
 ("refresh","Обновить список пакетов","Обновляет индексы подключённых подписанных APT-репозиториев."),
 ("configure","Завершить прерванную установку","Запускает dpkg --configure -a для незавершённых пакетов."),
 ("repair","Исправить зависимости","Завершает настройку пакетов и восстанавливает зависимости без удаления пакетов."),
 ("reinstall","Восстановить приложения Curto","Переустанавливает официальный набор Curto из подключённого APT-репозитория, сохраняя настройки."),
 ("network","Перезапустить сеть","Перезапускает NetworkManager. Текущие сетевые подключения временно прервутся.")
]
class Window(QWidget):
    def __init__(self):
        super().__init__();self.setWindowTitle("Curto Recovery");self.resize(790,690);self.setMinimumSize(580,530)
        self.setObjectName("root");self.setStyleSheet("""
        QWidget#root{background:#0b1424;color:#edf6ff;} QWidget{color:#eaf3ff;font-size:14px;}
        QFrame#card{background:#172a40;border:1px solid #3c5976;border-radius:16px;} QLabel#title{font-size:26px;font-weight:700;color:#9be9ff;} QLabel#muted{color:#a7bfd9;}
        QPushButton{padding:10px 15px;background:#28445c;border:1px solid #597f9d;border-radius:9px;} QPushButton:hover{background:#37627b;} QPushButton:disabled{background:#15263a;color:#788ba3;}
        QPlainTextEdit{background:#0c192a;border:1px solid #37526e;border-radius:10px;color:#c9e2f5;}""")
        l=QVBoxLayout(self);l.setContentsMargins(20,18,20,18);l.setSpacing(9)
        title=QLabel("Curto Recovery");title.setObjectName("title");l.addWidget(title)
        info=QLabel("Выберите безопасное действие. Для изменений потребуется пароль локального администратора.");info.setWordWrap(True);info.setObjectName("muted");l.addWidget(info)
        self.buttons=[]
        portal=QHBoxLayout()
        for action,name,desc in (("portal-on","Включить localhost:7192","Включить локальную диагностику и её автозапуск."),("portal-off","Выключить localhost:7192","Отключить службу и сохранить этот выбор после обновлений.")):
            btn=QPushButton(name);btn.clicked.connect(lambda _,a=action,n=name,d=desc:self.start(a,n,d));self.buttons.append(btn);portal.addWidget(btn)
        l.addLayout(portal)
        for action,name,desc in ACTIONS:
            frame=QFrame();frame.setObjectName("card");row=QHBoxLayout(frame)
            col=QVBoxLayout();head=QLabel(name);head.setStyleSheet("font-weight:650");col.addWidget(head)
            note=QLabel(desc);note.setObjectName("muted");note.setWordWrap(True);col.addWidget(note);row.addLayout(col,1)
            btn=QPushButton("Выполнить");btn.clicked.connect(lambda _,a=action,n=name,d=desc:self.start(a,n,d));self.buttons.append(btn);row.addWidget(btn);l.addWidget(frame)
        self.status=QLabel("Готово.");l.addWidget(self.status)
        self.log=QPlainTextEdit();self.log.setReadOnly(True);self.log.document().setMaximumBlockCount(1000);self.log.setPlaceholderText("Результат операции появится здесь.");l.addWidget(self.log,1)
        self.proc=QProcess(self);self.proc.setProcessChannelMode(QProcess.MergedChannels);self.proc.readyReadStandardOutput.connect(self.output);self.proc.finished.connect(self.finished);self.proc.errorOccurred.connect(self.error)
    def start(self,a,n,d):
        if self.proc.state()!=QProcess.NotRunning:return
        if QMessageBox.question(self,n,d+"\n\nПродолжить?",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        self.log.clear();self.status.setText("Ожидание авторизации или выполнения…")
        for b in self.buttons:b.setEnabled(False)
        self.proc.start("/usr/bin/pkexec",["/usr/libexec/curto-repair-admin",a])
    def output(self):
        text=bytes(self.proc.readAllStandardOutput()).decode("utf-8","replace")
        if text:self.log.appendPlainText(text.rstrip())
    def finished(self,code,kind):
        self.output();self.status.setText("Операция завершена." if code==0 and kind==QProcess.NormalExit else "Операция не завершена. Проверьте журнал или права администратора.")
        for b in self.buttons:b.setEnabled(True)
    def error(self,*_):
        self.status.setText("Не удалось запустить операцию.")
        for b in self.buttons:b.setEnabled(True)
    def closeEvent(self,event):
        if self.proc.state()!=QProcess.NotRunning:
            QMessageBox.information(self,"Curto Recovery","Дождитесь завершения операции.");event.ignore()
        else:event.accept()
if __name__=="__main__":
    app=QApplication(sys.argv);w=Window();w.show()
    if "--self-test" in sys.argv:
        app.processEvents();assert w.grab().save("/tmp/curto-recovery-preview.png");print("CURTO_RECOVERY_UI_OK");sys.exit(0)
    sys.exit(app.exec_())
