import os, sys, json, ctypes, urllib.parse
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTabWidget, QMenu, QInputDialog, QMessageBox
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BrowserOSDonet.App.1")
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "browser_data.json")
ICO_FILE = os.path.join(BASE_DIR, "boar.ico")

DONATE_URL = "https://donationalerts.com"  # <-- Вставь сюда свою реферальную ссылку

THEMES = {
    "Кибер-ночь": {"bg": "#0f172a", "bar": "#1e293b", "accent": "#3b82f6", "text": "#ffffff", "input": "#0b1120"},
    "Изумрудный": {"bg": "#06140e", "bar": "#0d261b", "accent": "#16a34a", "text": "#ffffff", "input": "#040d09"},
    "Аметист":    {"bg": "#150d24", "bar": "#24163d", "accent": "#a855f7", "text": "#ffffff", "input": "#0e0818"},
    "Светлая":    {"bg": "#f1f5f9", "bar": "#e2e8f0", "accent": "#2563eb", "text": "#0f172a", "input": "#ffffff"},
}

def get_home_html(t):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>BrowserOSDonet</title>
<style>
  * {{ box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }}
  body {{
    margin: 0; height: 100vh; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    background: {t['bg']}; color: {t['text']};
  }}
  h1 {{ font-size: 54px; margin: 0 0 8px 0; color: {t['accent']}; letter-spacing: 1px; }}
  p {{ margin: 0 0 28px 0; opacity: 0.75; font-size: 15px; }}
  .search-box {{ display: flex; gap: 10px; width: 100%; max-width: 580px; margin-bottom: 24px; }}
  input {{
    flex: 1; padding: 14px 20px; border-radius: 24px;
    border: 1px solid {t['accent']}; background: {t['bar']};
    color: {t['text']}; font-size: 15px; outline: none;
  }}
  button.go {{
    padding: 14px 26px; border-radius: 24px; border: none;
    background: {t['accent']}; color: #fff; font-weight: bold;
    font-size: 15px; cursor: pointer;
  }}
  button.go:hover {{ opacity: 0.9; }}
  .links {{ display: flex; gap: 12px; flex-wrap: wrap; justify-content: center; }}
  a.chip {{
    text-decoration: none; color: {t['text']}; background: {t['bar']};
    padding: 10px 18px; border-radius: 14px; font-size: 14px; font-weight: 500;
    border: 1px solid rgba(255,255,255,0.08); transition: 0.2s;
  }}
  a.chip:hover {{ background: {t['accent']}; color: #fff; }}
</style>
</head>
<body>
  <h1>DonatOS</h1>
  <p>на донатев нет донаты есть • Независимая браузерная система</p>
  <form class="search-box" onsubmit="go(event)">
    <input id="q" type="text" placeholder="Введите адрес сайта или поисковый запрос..." autofocus>
    <button class="go" type="submit">Перейти</button>
  </form>
  <div class="links">
    <a class="chip" href="{DONATE_URL}">🎁 Донат</a>
    <a class="chip" href="https://vkvideo.ru">▶️ VK Видео</a>
    <a class="chip" href="https://vk.com">💬 ВКонтакте</a>
    <a class="chip" href="https://youtube.com">📺 YouTube</a>
  </div>
  <script>
    function go(e) {{
      e.preventDefault();
      let v = document.getElementById('q').value.trim();
      if (!v) return;
      if (!v.includes(' ') && v.includes('.')) {{
        if (!v.startsWith('http://') && !v.startsWith('https://')) v = 'https://' + v;
        window.location.href = v;
      }} else {{
        window.location.href = 'https://google.com' + encodeURIComponent(v);
      }}
    }}
  </script>
</body>
</html>"""

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"theme": "Кибер-ночь", "bookmarks": [], "user": ""}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

class CustomWebPage(QWebEnginePage):
    def __init__(self, profile, browser):
        super().__init__(profile, browser)
        self.browser = browser

    def createWindow(self, _type):
        return self.browser.add_tab(open_home=False).page()

class BrowserOSDonet(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data = load_data()
        self.setWindowTitle("BrowserOSDonet")
        self.resize(1280, 820)
        if os.path.exists(ICO_FILE):
            self.setWindowIcon(QIcon(ICO_FILE))

        self.profile = QWebEngineProfile("BrowserOSDonetProfile", self)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.nav_bar = QWidget()
        nav = QHBoxLayout(self.nav_bar)
        nav.setContentsMargins(8, 6, 8, 6)
        nav.setSpacing(6)

        self.btn_back = QPushButton("◀️")
        self.btn_fwd = QPushButton("▶️")
        self.btn_reload = QPushButton("↻")
        self.btn_home = QPushButton("🏠")
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Введите URL или запрос...")
        self.btn_fav = QPushButton("⭐️")
        self.btn_new = QPushButton("+")
        self.btn_theme = QPushButton("🎨")
        self.btn_donate = QPushButton("🎁 Донат")
        self.btn_user = QPushButton(self.data["user"] if self.data["user"] else "Войти")

        for b in (self.btn_back, self.btn_fwd, self.btn_reload, self.btn_home, self.btn_fav, self.btn_new, self.btn_theme):
            b.setFixedSize(34, 34)

        self.btn_donate.setFixedHeight(34)
        self.btn_user.setFixedHeight(34)
        self.url_bar.setFixedHeight(34)

        for w in (self.btn_back, self.btn_fwd, self.btn_reload, self.btn_home, self.url_bar, self.btn_fav, self.btn_new, self.btn_theme, self.btn_donate, self.btn_user):
            nav.addWidget(w)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.sync_url)

        main_layout.addWidget(self.nav_bar)
        main_layout.addWidget(self.tabs)

        self.btn_back.clicked.connect(lambda: self.current_web().back())
        self.btn_fwd.clicked.connect(lambda: self.current_web().forward())
        self.btn_reload.clicked.connect(lambda: self.current_web().reload())
        self.btn_home.clicked.connect(lambda: self.load_home(self.current_web()))
        self.url_bar.returnPressed.connect(self.navigate)
        self.btn_new.clicked.connect(lambda: self.add_tab(open_home=True))
        self.btn_fav.clicked.connect(self.bookmarks_menu)
        self.btn_theme.clicked.connect(self.theme_menu)
        self.btn_donate.clicked.connect(lambda: self.add_tab(url=DONATE_URL, open_home=False))
        self.btn_user.clicked.connect(self.login_dialog)

        self.apply_theme(self.data.get("theme", "Кибер-ночь"))
        self.add_tab(open_home=True)

    def load_home(self, web):
        t = THEMES.get(self.data.get("theme", "Кибер-ночь"), THEMES["Кибер-ночь"])
        web.setHtml(get_home_html(t), QUrl("https://donatos.home"))
        if self.current_web() == web:
            self.url_bar.clear()

    def add_tab(self, url=None, open_home=True):
        web = QWebEngineView()
        web.setPage(CustomWebPage(self.profile, self))
        idx = self.tabs.addTab(web, "DonatOS")
        self.tabs.setCurrentIndex(idx)
        web.titleChanged.connect(lambda t, w=web: self.tabs.setTabText(self.tabs.indexOf(w), (t[:18] + "…") if len(t) > 18 else t))
        web.urlChanged.connect(lambda u, w=web: self.on_url_changed(u, w))
        if open_home or not url:
            self.load_home(web)
        else:
            web.setUrl(QUrl(url))
        return web

    def on_url_changed(self, u, web):
        if self.current_web() == web:
            s = u.toString()
            self.url_bar.setText("" if "donatos.home" in s else s)

    def close_tab(self, idx):
        if self.tabs.count() > 1:
            w = self.tabs.widget(idx)
            self.tabs.removeTab(idx)
            w.deleteLater()

    def current_web(self):
        return self.tabs.currentWidget()

    def sync_url(self):
        w = self.current_web()
        if w:
            s = w.url().toString()
            self.url_bar.setText("" if "donatos.home" in s else s)

    def navigate(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if " " not in text and "." in text:
            if not text.startswith(("http://", "https://")):
                text = "https://" + text
            self.current_web().setUrl(QUrl(text))
        else:
            q = urllib.parse.quote(text)
            self.current_web().setUrl(QUrl(f"https://google.com{q}"))

    def apply_theme(self, name):
        t = THEMES.get(name, THEMES["Кибер-ночь"])
        self.data["theme"] = name
        save_data(self.data)
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background: {t['bg']}; color: {t['text']}; font-family: 'Segoe UI'; font-size: 13px; }}
            QLineEdit {{ background: {t['input']}; color: {t['text']}; border: 1px solid {t['accent']}; border-radius: 10px; padding: 0 12px; }}
            QPushButton {{ background: {t['bar']}; color: {t['text']}; border: none; border-radius: 8px; font-weight: bold; padding: 0 10px; }}
            QPushButton:hover {{ background: {t['accent']}; color: #ffffff; }}
QTabBar::tab {{ background: {t['bar']}; color: {t['text']}; padding: 8px 16px; margin-right: 2px; border-top-left-radius: 8px; border-top-right-radius: 8px; }}
QTabBar::tab:selected {{ background: {t['accent']}; color: #ffffff; }}
""")
self.btn_donate.setStyleSheet("background: #16a34a; color: #ffffff; border-radius: 8px; font-weight: bold; padding: 0 12px;")
def theme_menu(self):
menu = QMenu(self)
for name in THEMES:
act = QAction(name, self)
act.triggered.connect(lambda checked, n=name: self.apply_theme(n))
menu.addAction(act)
menu.exec(self.btn_theme.mapToGlobal(self.btn_theme.rect().bottomLeft()))
def bookmarks_menu(self):
menu = QMenu(self)
add_act = QAction("➕ Добавить текущую страницу", self)
add_act.triggered.connect(self.add_bookmark)
menu.addAction(add_act)
menu.addSeparator()
for bm in self.data.get("bookmarks", []):
act = QAction(bm["title"], self)
act.triggered.connect(lambda checked, u=bm["url"]: self.add_tab(url=u, open_home=False))
menu.addAction(act)
menu.exec(self.btn_fav.mapToGlobal(self.btn_fav.rect().bottomLeft()))
def add_bookmark(self):
w = self.current_web()
s = w.url().toString()
if "donatos.home" in s:
return
self.data.setdefault("bookmarks", []).append({"title": w.title()[:25] or s, "url": s})
save_data(self.data)
QMessageBox.information(self, "Избранное", "Страница добавлена в закладки!")
def login_dialog(self):
email, ok = QInputDialog.getText(self, "Профиль BrowserOSDonet", "Введите ваш Email или никнейм:", text=self.data.get("user", ""))
if ok:
self.data["user"] = email.strip()
save_data(self.data)
self.btn_user.setText(self.data["user"] if self.data["user"] else "Войти")
if name == "main":
app = QApplication(sys.argv)
if os.path.exists(ICO_FILE):
app.setWindowIcon(QIcon(ICO_FILE))
win = BrowserOSDonet()
win.show()
sys.exit(app.exec())
