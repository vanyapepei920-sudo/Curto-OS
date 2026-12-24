#!/usr/bin/python3
import fcntl, os, shutil, subprocess, sys
from pathlib import Path
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QCheckBox,QFileDialog,QMessageBox)
FW=Path('/usr/share/OVMF')
BASE=Path.home()/'.local/share/curto/windows'
def firmware():
    for c,v in [('OVMF_CODE_4M.secboot.fd','OVMF_VARS_4M.ms.fd'),('OVMF_CODE_4M.fd','OVMF_VARS_4M.fd')]:
        if (FW/c).exists() and (FW/v).exists(): return FW/c,FW/v
    raise RuntimeError('OVMF firmware not found')
def commands():
    for command in ('qemu-system-x86_64','qemu-img','swtpm'):
        if not shutil.which(command): raise RuntimeError(command+' is missing')
    return firmware()
def mem_gib():
    return int(Path('/proc/meminfo').read_text().splitlines()[0].split()[1])/1024**2
def qargs(code,cpu,ram,cores,net,iso=''):
    args=['qemu-system-x86_64','-name','Curto Windows Space','-machine','q35,smm=on','-accel',cpu,
          '-cpu','host' if cpu=='kvm' else 'max','-m',str(ram),'-smp',str(cores),
          '-drive','if=pflash,format=raw,unit=0,readonly=on,file='+str(code),
          '-drive','if=pflash,format=raw,unit=1,file=vars.fd',
          '-chardev','socket,id=chrtpm,path=tpm.sock','-tpmdev','emulator,id=tpm0,chardev=chrtpm','-device','tpm-tis,tpmdev=tpm0',
          '-drive','file=windows.qcow2,format=qcow2,if=ide',
          '-drive','file=fat:ro:transfer,format=raw,if=ide,readonly=on','-nic','user,model=e1000e' if net else 'none',
          '-display','gtk','-vga','std','-device','qemu-xhci','-device','usb-tablet','-monitor','none','-serial','none']
    if iso: args+=['-drive','file='+iso.replace(', ', ', ').replace(',',',,')+',media=cdrom,readonly=on,if=ide','-boot','once=d']
    return args
class WindowsSpace(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Curto-OS · Windows Space')
        self.resize(650,480);self.iso='';self.vm=None;self.tpm=None;self.log=None
        BASE.mkdir(parents=True,exist_ok=True,mode=0o700);(BASE/'transfer').mkdir(exist_ok=True,mode=0o700);(BASE/'tpm').mkdir(exist_ok=True,mode=0o700)
        self.lock=open(BASE/'session.lock','a')
        fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        layout=QVBoxLayout(self);layout.setContentsMargins(24,24,24,24);layout.setSpacing(12)
        h=QLabel('WINDOWS SPACE');h.setStyleSheet('font-size:30px;font-weight:bold;color:#91ecff');layout.addWidget(h)
        intro=QLabel('Отдельная виртуальная машина Windows. Wine не используется. Для первого запуска нужен собственный ISO Windows и лицензия. EXE выполняется внутри гостевой Windows.');intro.setWordWrap(True);layout.addWidget(intro)
        self.status=QLabel('Выберите ISO Windows для первой установки.');self.status.setWordWrap(True);layout.addWidget(self.status)
        self.iso_button=QPushButton('Выбрать установочный ISO Windows');self.iso_button.clicked.connect(self.choose);layout.addWidget(self.iso_button)
        self.import_button=QPushButton('Добавить EXE в папку обмена');self.import_button.clicked.connect(self.add);layout.addWidget(self.import_button)
        self.net=QCheckBox('Разрешить Интернет в гостевой Windows (NAT)');layout.addWidget(self.net)
        self.start=QPushButton('Запустить Windows Space');self.start.clicked.connect(self.launch);layout.addWidget(self.start)
        info=QLabel('В гостевой системе откройте дополнительный диск с файлами обмена. Папка доступна только для чтения. Для добавления других файлов выключите Windows. Диск Windows — отдельный QCOW2, 80 ГБ (растёт по мере использования).');info.setWordWrap(True);layout.addWidget(info)
        layout.addStretch();self.timer=QTimer(self);self.timer.timeout.connect(self.poll)
        if (BASE/'windows.qcow2').exists():self.status.setText('Виртуальный диск уже существует. Запустите Windows или подключите установочный ISO.')
    def choose(self):
        path,_=QFileDialog.getOpenFileName(self,'ISO Windows','','Образы (*.iso)')
        if path:self.iso=path;self.status.setText('ISO: '+Path(path).name)
    def add(self,path=None):
        if not isinstance(path,str):path,_=QFileDialog.getOpenFileName(self,'Импорт Windows-приложения','','Приложения Windows (*.exe *.msi)')
        if not path:return
        p=Path(path)
        if not p.is_file() or p.suffix.lower() not in ('.exe','.msi'):return
        dest=BASE/'transfer'/p.name
        if dest.exists() and QMessageBox.question(self,'Windows Space','Перезаписать '+dest.name+'?')!=QMessageBox.Yes:return
        try:shutil.copyfile(p,dest);self.status.setText('Импортирован '+p.name+'. Откройте его с диска обмена внутри Windows.')
        except OSError as e:QMessageBox.warning(self,'Ошибка',str(e))
    def launch(self):
        try:
            code,vars_template=commands()
            if mem_gib()<6:raise RuntimeError('Для запуска Windows необходимо не менее 6 ГиБ RAM на хосте; рекомендовано 8 ГиБ и больше.')
            if not (BASE/'windows.qcow2').exists():
                if not self.iso:raise RuntimeError('Сначала выберите установочный ISO Windows.')
                if shutil.disk_usage(BASE).free<35*1024**3:raise RuntimeError('Освободите не менее 35 ГиБ на диске для установки Windows.')
                subprocess.run(['qemu-img','create','-f','qcow2','windows.qcow2','80G'],cwd=BASE,check=True)
            if not (BASE/'vars.fd').exists():shutil.copyfile(vars_template,BASE/'vars.fd')
            accel='kvm' if os.access('/dev/kvm',os.R_OK|os.W_OK) else 'tcg'
            if accel=='tcg' and QMessageBox.question(self,'Без ускорения','KVM недоступен. Программная эмуляция будет значительно медленнее. Продолжить?')!=QMessageBox.Yes:return
            (BASE/'tpm.sock').unlink(missing_ok=True)
            self.log=open(BASE/'vm.log','w')
            self.tpm=subprocess.Popen(['swtpm','socket','--tpm2','--tpmstate','dir=tpm','--ctrl','type=unixio,path=tpm.sock','--terminate'],cwd=BASE,stdout=self.log,stderr=self.log)
            import time
            for _ in range(40):
                if (BASE/'tpm.sock').exists():break
                if self.tpm.poll() is not None:raise RuntimeError('Не удалось запустить TPM.')
                time.sleep(.05)
            if not (BASE/'tpm.sock').exists():raise RuntimeError('Не удалось создать TPM socket.')
            ram=min(8192,max(4096,int(mem_gib()*1024*.5)));cores=min(4,max(2,(os.cpu_count() or 2)//2))
            self.vm=subprocess.Popen(qargs(code,accel,ram,cores,self.net.isChecked(),self.iso),cwd=BASE,stdout=self.log,stderr=self.log)
            self.status.setText('Windows Space запущен. Для выхода завершите работу Windows внутри виртуальной машины.')
            self.start.setEnabled(False);self.iso_button.setEnabled(False);self.import_button.setEnabled(False);self.net.setEnabled(False);self.timer.start(1000)
        except (OSError,RuntimeError,subprocess.CalledProcessError) as e:
            self.clean();QMessageBox.warning(self,'Windows Space',str(e))
    def clean(self):
        if self.tpm and self.tpm.poll() is None:
            self.tpm.terminate()
            try:self.tpm.wait(timeout=2)
            except subprocess.TimeoutExpired:self.tpm.kill();self.tpm.wait()
        if self.log:self.log.close()
        self.tpm=None;self.log=None
    def poll(self):
        if self.vm and self.vm.poll() is not None:
            rc=self.vm.returncode;self.vm=None;self.timer.stop();self.clean()
            self.status.setText('Windows Space остановлен.' if rc==0 else 'Ошибка запуска — подробности в '+str(BASE/'vm.log'))
            for b in (self.start,self.iso_button,self.import_button,self.net):b.setEnabled(True)
    def closeEvent(self,event):
        if self.vm and self.vm.poll() is None:
            QMessageBox.information(self,'Windows Space','Сначала завершите работу виртуальной машины.');event.ignore()
        else:self.clean();event.accept()
if __name__=='__main__':
    if '--self-test' in sys.argv:
        code,_=commands()
        assert 'q35,smm=on' in qargs(code,'tcg',4096,2,False)
        assert 'none' in qargs(code,'tcg',4096,2,False)
        print('CURTO_WINDOWS_OK');sys.exit(0)
    app=QApplication(sys.argv);app.setStyleSheet('QWidget{background:#101827;color:#e8f4ff;font-size:14px} QPushButton{padding:14px;border:1px solid #3b7296;border-radius:10px;background:#1a304a;text-align:left} QPushButton:hover{background:#28516b} QPushButton:disabled{color:#738298} QLabel{background:transparent}')
    try:
        w=WindowsSpace()
    except (OSError,RuntimeError) as err:
        QMessageBox.warning(None,'Windows Space',str(err));sys.exit(1)
    w.show()
    if len(sys.argv)>1:w.add(sys.argv[1])
    sys.exit(app.exec_())
