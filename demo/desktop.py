import sys
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import QApplication, QWidget
a = QApplication([]); dark = sys.argv[1] == "dark"
class Desktop(QWidget):
    def paintEvent(self, _):
        g = QLinearGradient(QPointF(0, 0), QPointF(self.width(), self.height()))
        for at, c in ((0, "#33290F" if dark else "#F8E8BE"), (1, "#17231F" if dark else "#EFE9DA")): g.setColorAt(at, QColor(c))
        q = QPainter(self); q.fillRect(self.rect(), g); q.end()
w = Desktop(); w.setAttribute(Qt.WidgetAttribute.WA_X11NetWmWindowTypeDesktop); w.setGeometry(a.primaryScreen().geometry()); w.show(); a.exec()
