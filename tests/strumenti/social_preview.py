"""Immagine di anteprima per i social (docs/social-preview.png, 1280x640) da uno screenshot del programma.

Uso:  python tests/strumenti/social_preview.py SCREENSHOT.png USCITA.png
      (SCREENSHOT di solito è mail.png di screenshot_readme.py; QT_QPA_PLATFORM=offscreen per farlo senza finestra)
Poi va caricata anche su GitHub: Settings -> General -> Social preview.
"""
import os
import sys
import base64
if len(sys.argv) != 3:
    sys.exit(__doc__)
if sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() == 0:
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--no-sandbox")
from PyQt6.QtCore import QTimer, QUrl
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1280px;height:640px;overflow:hidden;font-family:Inter,'Noto Sans',sans-serif;color:#E6E8F2;
background:radial-gradient(ellipse at 10% 30%,#2a2d55 0,transparent 45%),radial-gradient(ellipse at 0 100%,#173326 0,transparent 40%),#13141B;}
.grid{position:absolute;inset:0;background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:32px 32px}
.left{position:absolute;left:72px;top:118px;width:600px}
.logo{display:flex;align-items:center;gap:26px}
.logo svg{width:100px;height:100px;filter:drop-shadow(0 0 30px #6B79EE55)}
h1{margin:0;font-size:62px;font-weight:800;letter-spacing:-1px}
.sub{color:#9AA6FF;font-weight:700;font-size:20px;margin-top:4px}
p{font-size:26px;line-height:1.42;color:#C9CDE0;margin:40px 0 26px} b{color:#fff}
.chips span{display:inline-block;border:1px solid #33364a;background:#1c1d28;border-radius:20px;padding:8px 15px;margin:0 8px 10px 0;font-size:17px}
.chips .g{color:#5CD3A0;border-color:#2c5c48;background:#16261f}
.shot{position:absolute;left:690px;top:88px;width:760px;border-radius:12px;border:1px solid #3a3d52;box-shadow:0 30px 80px #000a;transform:perspective(1600px) rotateY(-8deg);transform-origin:left}
</style></head><body><div class="grid"></div>
<div class="left"><div class="logo"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
    <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A9B5FF"/><stop offset="1" stop-color="#6B79EE"/></linearGradient></defs>
    <rect x="6" y="6" width="116" height="116" rx="28" fill="#1A1B24"/>
    <rect x="22" y="34" width="84" height="58" rx="10" fill="none" stroke="url(#g)" stroke-width="7"/>
    <path d="M 24 40 L 64 68 L 104 40" fill="none" stroke="url(#g)" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="96" cy="88" r="15" fill="#13141B" stroke="#5CD3A0" stroke-width="6"/>
    <path d="M 89 88 L 94 93 L 103 83" fill="none" stroke="#5CD3A0" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
</svg><div><h1>PostaReader</h1><div class="sub">Windows · macOS · Linux</div></div></div>
<p>Leggi, cerca ed esporta in PDF<br><b>gli archivi di posta</b> — offline, senza server.<br>Con verifica delle <b>firme digitali</b>,<br>senza pixel di tracciamento.</p>
<div class="chips"><span>Zimbra · Carbonio</span><span>Gmail</span><span>Outlook .pst/.msg</span><span>Thunderbird</span><span>mbox · .eml</span><span class="g">PEC</span><span class="g">.p7m · PAdES · XAdES</span></div></div>
<img class="shot" src="@@SCREENSHOT@@"></body></html>"""

with open(sys.argv[1], "rb") as f:
    immagine = "data:image/png;base64," + base64.b64encode(f.read()).decode()
app = QApplication(sys.argv[:1])
vista = QWebEngineView()
vista.setFixedSize(1280, 640)
vista.page().setBackgroundColor(vista.palette().window().color())


def salva():
    vista.grab().save(os.path.abspath(sys.argv[2]))
    app.quit()


vista.loadFinished.connect(lambda ok: QTimer.singleShot(1500, salva))
vista.setHtml(HTML.replace("@@SCREENSHOT@@", immagine), QUrl("about:blank"))
vista.show()
app.exec()
