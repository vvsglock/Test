from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import *
from db_connection import get_connection
from quarities import *

class Manager(QWidget):
    def __init__(self, login_window = None):
        super().__init__()

        self.login_window = login_window

        uic.loadUi("manager.ui", self)

        self.back_btn.clicked.connect(self.go_back)

        self.prod_filter.addItem("Все поставщики")
        self.prod_filter.addItem("Обувь для вас")
        self.prod_filter.addItem("Kari")

        self.prod_filter.currentTextChanged.connect(self.get_prod_filter)

        self.orders_filter.addItem("Все статусы")
        self.orders_filter.addItem("Новый")
        self.orders_filter.addItem("Завершен")

        self.orders_filter.currentTextChanged.connect(self.get_orders_filter)

        self.load_prod()

        self.load_orders()

    def get_prod_filter(self, text):
        self.load_prod(text)

    def get_orders_filter(self, text):
        self.load_orders(text)

    def go_back(self):
        self.close()
        self.login_window.show()

    def load_prod(self, sup=None):
        self.prod_list.clear()

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        if sup is None or sup == "Все поставщики":
            cursor.execute(load_products)
        else:
            cursor.execute(load_filter_prod, (sup,))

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

    def load_orders(self, status=None):
        self.orders_list.clear()

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        if status is None or status == "Все статусы":
            cursor.execute(load_orders)
        else:
            cursor.execute(load_orders_filter, (status,))

        orders = cursor.fetchall()

        for order in orders:
            widget = uic.loadUi("order_card.ui")

            widget.art_label.setText(f"Артикул заказа: {order['order_id']}")

            widget.status_label.setText(f"Статус заказа: {order['status']}")

            widget.address_label.setText(f"Адресс пункта выдачи: г.{order['city']}, ул.{order['street']}, дом {order['home']}")

            widget.order_date_label.setText(f"Дата заказа: {order['order_date']}")

            if order['delivery_date']:
                widget.delivery_date_label.setText(f"{order['delivery_date']}")
            else:
                widget.delivery_date_label.setText(f"Ожидается")

            item = QListWidgetItem()
            item.setSizeHint(widget.sizeHint())

            self.orders_list.addItem(item)
            self.orders_list.setItemWidget(item, widget)


