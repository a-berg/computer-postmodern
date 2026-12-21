"""Optional Chromium rendering check using Qt WebEngine and an offscreen display."""

import os

from check_browser import inspect_pixels
from check_candidate import HINT, ROOT
from PySide6.QtCore import QTimer, QUrl, qVersion
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineProfile,
    qWebEngineChromiumVersion,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication


def main():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    app = QApplication([])
    profile = QWebEngineProfile(app)
    assert profile.isOffTheRecord()
    view = QWebEngineView()
    page = QWebEnginePage(profile, view)
    view.setPage(page)
    view.resize(1100, 864)
    path = HINT / "qt.png"
    print(qVersion(), qWebEngineChromiumVersion())

    def capture():
        app.exit(0 if view.grab().save(str(path)) else 1)

    def title(text):
        if text == "CPM fonts loaded":
            QTimer.singleShot(500, capture)
        if text == "CPM font error":
            app.exit(2)

    view.titleChanged.connect(title)
    view.show()
    view.load(QUrl.fromLocalFile(str(ROOT / "specimens/validation.html")))
    QTimer.singleShot(30000, lambda: app.exit(3))
    code = app.exec()
    view.close()
    assert code == 0, code
    inspect_pixels(path)


if __name__ == "__main__":
    main()
