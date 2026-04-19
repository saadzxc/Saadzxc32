import sys
from PyQt5.QtCore import QUrl
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QToolBar,
    QAction,
    QLineEdit,
    QTabWidget,
    QWidget,
    QVBoxLayout,
)
from PyQt5.QtWebEngineWidgets import QWebEngineView

HOME_URL = "https://duckduckgo.com"


class BrowserTab(QWidget):
    def __init__(self, url=HOME_URL, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.view = QWebEngineView()
        self.view.setUrl(QUrl(url))
        layout.addWidget(self.view)


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini Browser")
        self.resize(1200, 800)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.setCentralWidget(self.tabs)

        nav = QToolBar("Navigation")
        self.addToolBar(nav)

        back = QAction("\u2190", self)
        back.triggered.connect(lambda: self.current_view() and self.current_view().back())
        nav.addAction(back)

        forward = QAction("\u2192", self)
        forward.triggered.connect(lambda: self.current_view() and self.current_view().forward())
        nav.addAction(forward)

        reload_act = QAction("\u27f3", self)
        reload_act.triggered.connect(lambda: self.current_view() and self.current_view().reload())
        nav.addAction(reload_act)

        home = QAction("Home", self)
        home.triggered.connect(self.go_home)
        nav.addAction(home)

        new_tab = QAction("+", self)
        new_tab.triggered.connect(lambda: self.add_tab())
        nav.addAction(new_tab)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        nav.addWidget(self.url_bar)

        self.add_tab(HOME_URL)

    def current_view(self):
        tab = self.tabs.currentWidget()
        return tab.view if tab else None

    def add_tab(self, url=HOME_URL):
        tab = BrowserTab(url)
        index = self.tabs.addTab(tab, "New Tab")
        self.tabs.setCurrentIndex(index)
        tab.view.urlChanged.connect(lambda qurl, t=tab: self.update_url(qurl, t))
        tab.view.titleChanged.connect(lambda title, t=tab: self.update_title(title, t))
        return tab

    def close_tab(self, index):
        if self.tabs.count() <= 1:
            return
        self.tabs.removeTab(index)

    def on_tab_changed(self, index):
        view = self.current_view()
        if view:
            self.url_bar.setText(view.url().toString())

    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return
        if "://" not in text:
            if "." in text and " " not in text:
                text = "https://" + text
            else:
                text = "https://duckduckgo.com/?q=" + text.replace(" ", "+")
        view = self.current_view()
        if view:
            view.setUrl(QUrl(text))

    def go_home(self):
        view = self.current_view()
        if view:
            view.setUrl(QUrl(HOME_URL))

    def update_url(self, qurl, tab):
        if tab is self.tabs.currentWidget():
            self.url_bar.setText(qurl.toString())

    def update_title(self, title, tab):
        index = self.tabs.indexOf(tab)
        if index != -1:
            self.tabs.setTabText(index, (title[:25] + "\u2026") if len(title) > 25 else title or "New Tab")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Mini Browser")
    window = Browser()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
