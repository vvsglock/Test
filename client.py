from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import *
from db_connection import get_connection
from quarities import *

class Client(QWidget):
    def __init__(self, login_window=None):
        super().__init__()

        self.login_window = login_window

        uic.loadUi("client.ui", self)

        self.back_btn.clicked.connect(self.go_back)

        self.load_prod()

    def go_back(self):
        self.close()
        self.login_window.show()

    def load_prod(self):
        self.prod_list.clear()

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(load_products)
        products = cursor.fetchall()

        for prod in products:
            widget = uic.loadUi("prod_card.ui")

            if prod['photo']:
                pixmap = QPixmap(prod['photo'])
                widget.photo_label.setPixmap(pixmap)
                widget.photo_label.setScaledContents(True)
            else:
                pixmap = QPixmap("picture.png")
                widget.photo_label.setPixmap(pixmap)
                widget.photo_label.setScaledContents(True)

            widget.name_label.setText(f"{prod['cat']} | {prod['name']}")

            widget.desc_label.setText(f"Описание: {prod['description']}")

            widget.man_label.setText(f"Производитель: {prod['man']}")

            widget.sup_label.setText(f"Поставщик: {prod['sup']}")

            price = int(prod['price'])
            discount = int(prod['discount'])

            if discount > 0:
                new_price = int(price - (price * (discount / 100)))
                widget.price_label.setText(f"Цена: <span style='color:red;text-decoration:line-through'> {price} </span> {new_price}")
            else:
                widget.price_label.setText(f"Цена: {price}")

            widget.unit_label.setText(f"Единица измерения: {prod['unit']}")

            widget.count_label.setText(f"Количество на складе: {prod['stock_quantity']}")

            widget.discount_label.setText(f"{discount} %")

            if discount > 15:
                widget.setStyleSheet("background-color:#2E8B57")

            count = int(prod['stock_quantity'])

            if count == 0:
                widget.setStyleSheet("background-color: lightblue")

            item = QListWidgetItem()
            item.setSizeHint(widget.sizeHint())

            self.prod_list.addItem(item)
            self.prod_list.setItemWidget(item, widget)