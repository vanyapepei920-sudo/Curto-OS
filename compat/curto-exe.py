#!/usr/bin/python3
import sys,os
from pathlib import Path
sys.path.insert(0,"/usr/lib/curto-exe")
from engine import PE,CPU,PEError,GuestError,describe,safe_text
DEMO="/usr/share/curto-exe/examples/hello-console.exe"
DEMO_GUI="/usr/share/curto-exe/examples/message-box.exe"
def run_cli(path,inspect=False):
    cpu=None
    try:
        pe=PE.from_file(path)
        if inspect:print(safe_text(describe(pe)));return 0
        cpu=CPU(pe)
        code,out,steps=cpu.run()
        print(out,end="" if out.endswith("\n") else "\n")
        print(f"[Curto EXE] Guest exited with code {code}; {steps} interpreted instructions.")
        return 0
    except (OSError,PEError,GuestError,ValueError) as e:
        if cpu and cpu.output:print("".join(cpu.output))
        print("[Curto EXE] Stopped: "+safe_text(str(e)),file=sys.stderr);return 1
def gui(argv):
    from PyQt5.QtCore import QProcess,Qt,QTimer
    from PyQt5.QtGui import QIcon
    from PyQt5.QtWidgets import QApplication,QWidget,QLabel,QTextEdit,QPushButton,QFileDialog,QVBoxLayout,QHBoxLayout,QMessageBox
    class Window(QWidget):
        def __init__(self):
            super().__init__();self.setObjectName("root");self.path=None;self.proc=None
            self.setWindowTitle("Curto EXE · Lab");self.resize(830,610);self.setMinimumSize(640,480);self.setWindowIcon(QIcon.fromTheme("application-x-executable"))
            self.setStyleSheet("""
            QWidget#root{background:#0b0e1c;} QWidget{color:#eaf1ff;font-size:14px;}
            QLabel{background:transparent;} QLabel#heading{font-size:30px;font-weight:700;color:#9cecff;}
            QLabel#muted{color:#b4cbe6;}
            QPushButton{background:#263e59;color:white;border:1px solid #50789d;border-radius:10px;padding:10px;} QPushButton:hover{background:#3a688c;} QPushButton:disabled{color:#7d92ac;}
            QPushButton#primary{background:#65d9ee;color:#082037;font-weight:700;border:1px solid #a7f4ff;} QPushButton#primary:disabled{background:#263e59;color:#87a0ba;}
            QTextEdit{background:#101b31;color:#d9ecff;border:1px solid #405b7b;border-radius:10px;}
            QMessageBox{background:#152139;}
            """)
            l=QVBoxLayout(self);l.setContentsMargins(22,20,22,20);l.setSpacing(12)
            head=QLabel("Curto EXE Lab");head.setObjectName("heading");l.addWidget(head)
            note=QLabel("Экспериментальный собственный интерпретатор Windows x86-64. Совместимость с более сложными программами, .NET, DirectX и играми пока отсутствует.");note.setObjectName("muted");note.setWordWrap(True);l.addWidget(note)
            row=QHBoxLayout();choose=QPushButton("Открыть EXE…");choose.clicked.connect(self.choose);row.addWidget(choose)
            demo=QPushButton("Тест: консоль");demo.clicked.connect(lambda:self.load(DEMO));row.addWidget(demo)
            demo2=QPushButton("Тест: окно");demo2.clicked.connect(lambda:self.load(DEMO_GUI));row.addWidget(demo2);l.addLayout(row)
            self.name=QLabel("Файл не выбран");self.name.setTextFormat(Qt.PlainText);self.name.setWordWrap(True);l.addWidget(self.name)
            self.info=QTextEdit();self.info.setReadOnly(True);self.info.setMaximumHeight(150);l.addWidget(self.info)
            row=QHBoxLayout();self.start=QPushButton("Запустить в интерпретаторе");self.start.setObjectName("primary");self.start.setEnabled(False);self.start.clicked.connect(self.start_run);row.addWidget(self.start,1)
            self.stop=QPushButton("Остановить");self.stop.setEnabled(False);self.stop.clicked.connect(self.stop_run);row.addWidget(self.stop);l.addLayout(row)
            self.output=QTextEdit();self.output.setReadOnly(True);self.output.setPlaceholderText("Вывод виртуальной программы");l.addWidget(self.output,1)
            label=QLabel("Гостевые инструкции выполняются в ограниченной виртуальной памяти. Доступ гостя к файлам, сети и системным вызовам не реализован.");label.setWordWrap(True);label.setObjectName("muted");l.addWidget(label)
        def choose(self):
            path,_=QFileDialog.getOpenFileName(self,"Выберите файл EXE","","Windows executables (*.exe *.EXE)")
            if path:self.load(path)
        def load(self,path):
            if self.proc:return
            self.path=None;self.start.setEnabled(False);self.output.clear();self.name.setText(Path(path).name)
            try:
                pe=PE.from_file(path);self.info.setPlainText(describe(pe));self.path=path;self.start.setEnabled(True)
            except (OSError,PEError,ValueError) as e:self.info.setPlainText("Не удалось открыть: "+str(e))
        def start_run(self):
            if self.proc or not self.path:return
            if QMessageBox.question(self,"Curto EXE","Выполнить файл в ограниченном интерпретаторе? Поддерживается только часть инструкций и функций Windows.")!=QMessageBox.Yes:return
            self.output.clear();self.start.setEnabled(False);self.stop.setEnabled(True)
            p=QProcess(self);self.proc=p;p.setProcessChannelMode(QProcess.MergedChannels)
            def read():
                text=bytes(p.readAllStandardOutput()).decode("utf-8","replace")
                self.output.setPlainText((self.output.toPlainText()+text)[-70000:]);bar=self.output.verticalScrollBar();bar.setValue(bar.maximum())
            def done(code,status):
                if self.proc is not p:return
                read();self.proc=None;p.deleteLater();self.start.setEnabled(True);self.stop.setEnabled(False)
            p.readyReadStandardOutput.connect(read);p.finished.connect(done);p.errorOccurred.connect(lambda e:done(127,0) if e==QProcess.FailedToStart else None)
            p.start("/usr/bin/curto-exe",["--run",self.path])
            QTimer.singleShot(12000,lambda:p.kill() if self.proc is p else None)
        def stop_run(self):
            if self.proc:self.proc.kill()
        def closeEvent(self,event):
            if self.proc:self.proc.kill()
            event.accept()
    app=QApplication([sys.argv[0]]);w=Window();w.show()
    if argv==["--self-test"]:
        w.load(DEMO);assert w.path
        code,out,steps=CPU(PE.from_file(DEMO)).run()
        assert code==0 and "Hello from Curto EXE!" in out
        w.output.setPlainText(out);app.processEvents();assert w.grab().save("/tmp/curto-exe-preview.png");print("CURTO_EXE_UI_OK");return 0
    if argv:w.load(argv[0])
    return app.exec_()
if __name__=="__main__":
    args=sys.argv[1:]
    if args and args[0] in ("--run","--inspect"):
        if len(args)!=2:print("Usage: curto-exe --run|--inspect FILE.exe");sys.exit(2)
        sys.exit(run_cli(args[1],args[0]=="--inspect"))
    if args==["--help"]:print("curto-exe [FILE.exe] | --inspect FILE.exe | --run FILE.exe");sys.exit(0)
    sys.exit(gui(args))
