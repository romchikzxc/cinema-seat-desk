import sqlite3
import sys
from pathlib import Path
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QInputDialog, QMessageBox, QGridLayout, QComboBox)
from model import Store

STYLE = """
QWidget{font: 15px 'DejaVu Sans'; color:#1e364b; background:#f4f7fa}
QLabel{padding:7px} QLabel#title{font-size:22px;font-weight:bold;color:#173c60}
QTableWidget,QLineEdit,QComboBox{background:white;border:1px solid #b3c4cf;padding:8px}
QHeaderView::section{background:#d4e5ee;padding:8px;border:0}
QPushButton{background:#12675e;color:white;border:0;border-radius:5px;padding:12px}
QPushButton:hover{background:#214863}
"""

class Window(QWidget):
    def __init__(self, db):
        super().__init__()
        self.store = db
        self.setWindowTitle('Касса кинотеатра')
        self.resize(870, 540)
        col = QVBoxLayout(self)
        col.addWidget(QLabel('КИНОЗАЛ     /     УЧЕБНАЯ КАССА', objectName='title'))
        self.combo = QComboBox()
        for num, film, start, price in db.sessions():
            self.combo.addItem(f'{start}      {film}      •      {price} ₽', (num,price))
        col.addWidget(self.combo)
        screen = QLabel('Э К Р А Н')
        screen.setAlignment(Qt.AlignCenter)
        col.addWidget(screen)
        grid = QGridLayout()
        col.addLayout(grid)
        self.buttons = {}
        for n in range(1,33):
            b = QPushButton(str(n))
            b.clicked.connect(lambda _, seat=n: self.toggle(seat))
            grid.addWidget(b,(n-1)//8,(n-1)%8)
            self.buttons[n] = b
        col.addWidget(QLabel('Синий — свободно     •     Бирюзовый — выбор     •     Серый — продано (возврат по нажатию)'))
        self.summary = QLabel()
        col.addWidget(self.summary)
        sell = QPushButton('Оформить билеты')
        sell.clicked.connect(self.sell)
        col.addWidget(sell)
        self.chosen = set()
        self.combo.currentIndexChanged.connect(self.reset)
        self.reset()

    def reset(self):
        self.chosen.clear()
        self.refresh()

    def refresh(self):
        show, price = self.combo.currentData()
        taken = self.store.occupied(show)
        self.chosen.difference_update(taken)
        for n,b in self.buttons.items():
            color = '#687787' if n in taken else '#007665' if n in self.chosen else '#27446b'
            b.setStyleSheet('background:'+color)
        self.summary.setText(f'Свободно: {32-len(taken)}    Выбрано: {len(self.chosen)}    Сумма: {price*len(self.chosen)} ₽')

    def toggle(self,n):
        show, _ = self.combo.currentData()
        if n in self.store.occupied(show):
            if QMessageBox.question(self,'Возврат',f'Вернуть билет на место {n}?') == QMessageBox.Yes:
                try:
                    self.store.refund(show,n)
                except (ValueError,sqlite3.Error) as exc:
                    QMessageBox.warning(self,'Возврат',str(exc))
        else:
            self.chosen.symmetric_difference_update({n})
        self.refresh()

    def sell(self):
        try:
            show, _ = self.combo.currentData()
            total = self.store.sale(show,self.chosen)
            seats = ', '.join(map(str, sorted(self.chosen)))
            QMessageBox.information(self,'Продажа',f'{self.combo.currentText()}\nМеста: {seats}\nИтого: {total} ₽')
        except (ValueError,sqlite3.Error) as exc:
            QMessageBox.warning(self,'Проверка',str(exc))
        self.reset()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Window(Store(str(Path(__file__).with_name('local.sqlite3'))))
    window.show()
    sys.exit(app.exec_())
