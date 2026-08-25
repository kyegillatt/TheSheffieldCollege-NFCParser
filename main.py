import sys
from pathlib import Path
from binascii import hexlify
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFileDialog, QTextEdit
from PySide6.QtGui import QFont, QDragEnterEvent, QDropEvent, QIcon, QPixmap, QGuiApplication
from PySide6.QtCore import Qt, QMimeData

class DropArea(QWidget):
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setFixedSize(620, 380)
        self.setObjectName("dropArea")

        logo = QLabel()
        pix = QPixmap(64, 64)
        pix.fill(Qt.transparent)
        logo.setPixmap(QPixmap(""))

        self.title = QLabel("Sheffield College UID Reader")
        self.title.setObjectName("title")
        self.subtitle = QLabel("Drop a .nfc file from your Flipper Zero here")
        self.subtitle.setObjectName("subtitle")

        self.uid_label = QLabel("")
        self.uid_label.setObjectName("uid")
        self.uid_label.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setObjectName("preview")
        self.preview.setFixedHeight(120)

        self.open_btn = QPushButton("Open .nfc")
        self.open_btn.clicked.connect(self.open_file)
        self.copy_btn = QPushButton("Copy UID")
        self.copy_btn.clicked.connect(self.copy_uid)
        self.copy_btn.setEnabled(False)

        top = QVBoxLayout()
        top.setSpacing(8)
        top.addWidget(self.title, alignment=Qt.AlignHCenter)
        top.addWidget(self.subtitle, alignment=Qt.AlignHCenter)
        top.addStretch(1)
        top.addWidget(self.uid_label, alignment=Qt.AlignHCenter)
        top.addWidget(self.preview)

        btns = QHBoxLayout()
        btns.addStretch(1)
        btns.addWidget(self.open_btn)
        btns.addWidget(self.copy_btn)

        top.addLayout(btns)
        top.addStretch(1)
        self.setLayout(top)
        self._current_uid = ""

    def dragEnterEvent(self, e: QDragEnterEvent):
        if e.mimeData().hasUrls():
            urls = e.mimeData().urls()
            if urls and urls[0].toLocalFile().lower().endswith('.nfc'):
                e.acceptProposedAction()
                return
        e.ignore()

    def dropEvent(self, e: QDropEvent):
        urls = e.mimeData().urls()
        if not urls:
            return
        path = urls[0].toLocalFile()
        if not path.lower().endswith('.nfc'):
            return
        self.load_and_parse(Path(path))

    def open_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open .nfc file", str(Path.home()), "NFC files (*.nfc)")
        if p:
            self.load_and_parse(Path(p))

    def load_and_parse(self, path: Path):
        try:
            data = path.read_bytes()
        except Exception as e:
            self.uid_label.setText("Failed to read file")
            self.preview.setPlainText(str(e))
            self.copy_btn.setEnabled(False)
            return
        uid, method = parse_uid(data)
        if uid:
            formatted = format_uid(uid)
            self._current_uid = formatted
            self.uid_label.setText(formatted)
            self.preview.setPlainText(f"Detected by: {method}\n\nHEX: {hexlify(uid).decode()}\n\nPreview (first 256 bytes):\n" + hexlify(data[:256]).decode())
            self.copy_btn.setEnabled(True)
        else:
            self._current_uid = ""
            self.uid_label.setText("UID not found")
            self.preview.setPlainText("No recognizable UID was found in this file.")
            self.copy_btn.setEnabled(False)

    def copy_uid(self):
        if not self._current_uid:
            return
        clipboard = QGuiApplication.clipboard()
        clipboard.setText(self._current_uid)


def parse_uid(data: bytes):
    try:
        text = data.decode('utf-8', errors='ignore')
    except Exception:
        text = ''
    import re
    m = re.search(r'UID\s*[:=]\s*([0-9A-Fa-f:\-\s]{8,30})', text)
    if m:
        s = m.group(1).replace(':', '').replace('-', '').replace(' ', '')
        try:
            b = bytes.fromhex(s)
            if 4 <= len(b) <= 10:
                return b, 'text: UID field'
        except Exception:
            pass
    m2 = re.search(r'0x([0-9A-Fa-f]{8,30})', text)
    if m2:
        s = m2.group(1)
        try:
            b = bytes.fromhex(s)
            if 4 <= len(b) <= 10:
                return b, 'text: 0x hex'
        except Exception:
            pass
    hexmatches = re.findall(r'([0-9A-Fa-f]{8,20})', text)
    for h in hexmatches:
        try:
            b = bytes.fromhex(h)
            if 4 <= len(b) <= 10:
                return b, 'text: heuristic hex'
        except Exception:
            pass
    for length in (4, 7, 10):
        for i in range(0, len(data) - length + 1):
            candidate = data[i:i+length]
            if all(x == 0x00 for x in candidate):
                continue
            if candidate.count(candidate[0]) == length:
                continue
            return candidate, f'binary: {length} bytes at {i}'
    return None, ''


def format_uid(b: bytes):
    return ':'.join(f'{x:02X}' for x in b)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet('''
    QWidget#dropArea{background: qlineargradient(x1:0 y1:0, x2:1 y2:1, stop:0 #f7f9fc, stop:1 #eef3fb); border-radius:14px; padding:18px}
    QLabel#title{font-size:20px; font-weight:600; color:#1b2b44}
    QLabel#subtitle{font-size:12px; color:#5b6b86}
    QLabel#uid{font-size:18px; font-weight:700; color:#0b3b6f}
    QTextEdit#preview{background:#ffffff; border-radius:10px; border:1px solid #e0e6ef; padding:8px}
    QPushButton{background:#0b78d1; color:white; padding:8px 14px; border-radius:10px}
    QPushButton:disabled{background:#9bb7dd}
    ''')
    w = QWidget()
    w.setWindowTitle('Sheffield College UID Reader')
    w.setFixedSize(660, 440)
    layout = QVBoxLayout()
    layout.setContentsMargins(20, 20, 20, 20)
    drop = DropArea()
    layout.addWidget(drop)
    w.setLayout(layout)
    w.setWindowIcon(QIcon())
    w.show()
    sys.exit(app.exec())


# Why u reading my code??? (if you see this send me an email at: contact@kyegillatt.xyz)