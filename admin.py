from PyQt6 import uic
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import *
from numpy.ma.core import swapaxes

from db_connection import get_connection
from quarities import *
import sys

import traceback


def exception_hook(exctype, value, tb):
    traceback.print_exception(exctype, value, tb)


sys.excepthook = exception_hook

class Admin(QWidget):
    def __init__(self, login_window = None):
        super().__init__()

        self.login_window = login_window

        uic.loadUi("admin.ui", self)

        self.back_btn.clicked.connect(self.go_back)

        self.prod_filter.addItem("Все поставщики")
        self.prod_filter.addItem("Обувь для вас")
        self.prod_filter.addItem("Kari")

        self.prod_filter.currentTextChanged.connect(self.get_prod_filter)

        self.orders_filter.addItem("Все статусы")
        self.orders_filter.addItem("Новый")
        self.orders_filter.addItem("Завершен")

        self.orders_filter.currentTextChanged.connect(self.get_orders_filter)

        self.add_prod_btn.clicked.connect(self.add_prod)

        self.add_order_btn.clicked.connect(self.add_order)

        self.prod_list.itemClicked.connect(self.on_prod_clicked)

        self.orders_list.itemClicked.connect(self.on_order_clicked)

        self.load_prod()

        self.load_orders()

    def on_prod_clicked(self, item):
        widget = self.prod_list.itemWidget(item)

        self.win = ProdActions(parent=self, item=item, widget=widget)
        self.win.show()

    def on_order_clicked(self, item):
        widget = self.orders_list.itemWidget(item)

        self.win = OrderActions(parent=self, item=item, widget=widget)
        self.win.show()

    def add_prod(self):
        self.win = AddProd(self)
        self.win.show()

    def add_order(self):
        self.win = AddOrder(self)
        self.win.show()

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

            widget.prod_id = prod['product_id']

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

            widget.order_id = order['order_id']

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


class AddProd(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.parent = parent

        uic.loadUi("add_prod.ui", self)

        self.sup_input.addItem("Обувь для вас")
        self.sup_input.addItem("Kari")

        self.man_input.addItem("Kari")
        self.man_input.addItem("Marco Tozzi")
        self.man_input.addItem("Рос")
        self.man_input.addItem("Rieker")
        self.man_input.addItem("Alessio Nesca")
        self.man_input.addItem("CROSBY")

        self.cat_input.addItem("Женская обувь")
        self.cat_input.addItem("Мужская обувь")

        self.add_btn.clicked.connect(self.get_add)

    def get_add(self):
        art = self.art_input.text()
        name = self.name_input.text()
        unit = self.unit_input.text()
        price = self.price_input.text()

        sup_text = self.sup_input.currentText()
        man_text = self.man_input.currentText()
        cat_text = self.cat_input.currentText()

        discount = self.dicsount_input.text()
        count = self.count_input.text()
        desc = self.desc_input.text()
        photo = self.photo_input.text()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("select supplier_id from suppliers where name = %s", (sup_text,))
        data1 = cursor.fetchone()
        sup = data1[0]

        cursor.execute("select manufacture_id from manufactures where name = %s", (man_text,))
        data2 = cursor.fetchone()
        man = data2[0]

        cursor.execute("select category_id from categories where name = %s", (cat_text,))
        data3 = cursor.fetchone()
        cat = data3[0]

        cursor.execute(add_prod_q, (art, name, unit, price, sup, man, cat, discount, count, desc, photo))
        connection.commit()

        QMessageBox.information(self, "Готово", "Товар добавлен")

        if self.parent:
            self.parent.load_prod()

        self.close()

class AddOrder(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.parent = parent

        uic.loadUi("add_order.ui", self)

        self.add_btn.clicked.connect(self.get_add)

    def get_add(self):
        order_date = self.order_date_input.text()
        delivery_date = None
        if self.delivery_date_input.text() != "":
            delivery_date = self.delivery_date_input.text()
        pickup_id = self.pickup_id_input.text()
        client_id = self.clinet_id_input.text()
        code = self.code_input.text()
        status = self.status_input.text()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(add_order_q, (order_date, delivery_date, pickup_id, client_id, code, status))
        connection.commit()

        QMessageBox.information(self, "Готово", "Товар добавлен")

        if self.parent:
            self.parent.load_orders()

        self.close()


class ProdActions(QWidget):
    def __init__(self, parent=None, item=None, widget=None):
        super().__init__()

        self.parent = parent
        self.item = item
        self.widget = widget

        uic.loadUi("prod_act.ui", self)

        self.sup_input.addItem("Обувь для вас")
        self.sup_input.addItem("Kari")

        self.man_input.addItem("Kari")
        self.man_input.addItem("Marco Tozzi")
        self.man_input.addItem("Рос")
        self.man_input.addItem("Rieker")
        self.man_input.addItem("Alessio Nesca")
        self.man_input.addItem("CROSBY")

        self.cat_input.addItem("Женская обувь")
        self.cat_input.addItem("Мужская обувь")

        self.change_btn.clicked.connect(self.get_change)

        self.de_btn.clicked.connect(self.get_del)

        self.load_data()

    def load_data(self):
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(load_prod_data, (self.widget.prod_id,))
        data = cursor.fetchone()

        cursor.execute("select name from categories where category_id = %s", (data['category_id'],))
        cat_id = cursor.fetchone()
        cat = cat_id['name']

        cursor.execute("select name from manufactures where manufacture_id = %s", (data['manufacture_id'],))
        man_id = cursor.fetchone()
        man = man_id['name']

        cursor.execute("select name from suppliers where supplier_id = %s", (data['supplier_id'],))
        sup_id = cursor.fetchone()
        sup = sup_id['name']

        self.art_input.setText(data['articul'])
        self.name_input.setText(data['name'])
        self.unit_input.setText(data['unit'])
        self.price_input.setText(str(data['price']))
        self.sup_input.setCurrentText(str(sup))
        self.man_input.setCurrentText(str(man))
        self.cat_input.setCurrentText(str(cat))
        self.dicsount_input.setText(str(data['discount']))
        self.count_input.setText(str(data['stock_quantity']))
        self.desc_input.setText(data['description'])
        self.photo_input.setText(data['photo'])

    def get_change(self):
        art = self.art_input.text()
        name = self.name_input.text()
        unit = self.unit_input.text()
        price = self.price_input.text()

        sup_text = self.sup_input.currentText()
        man_text = self.man_input.currentText()
        cat_text = self.cat_input.currentText()

        discount = self.dicsount_input.text()
        count = self.count_input.text()
        desc = self.desc_input.text()
        photo = self.photo_input.text()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("select supplier_id from suppliers where name = %s", (sup_text,))
        data1 = cursor.fetchone()
        sup = data1[0]

        cursor.execute("select manufacture_id from manufactures where name = %s", (man_text,))
        data2 = cursor.fetchone()
        man = data2[0]

        cursor.execute("select category_id from categories where name = %s", (cat_text,))
        data3 = cursor.fetchone()
        cat = data3[0]

        cursor.execute(update_prod, (art, name, unit, price, sup, man, cat, discount, count, desc, photo, self.widget.prod_id))
        connection.commit()

        QMessageBox.information(self, "Готово", f"Товар с ID {self.widget.prod_id} изменен")

        if self.parent:
            self.parent.load_prod()

        self.close()

    def get_del(self):
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("delete from products where product_id = %s", (self.widget.prod_id,))
        connection.commit()

        QMessageBox.information(self, "Готово", f"Товар с ID {self.widget.prod_id} удален")

        if self.parent:
            self.parent.load_prod()

        self.close()


class OrderActions(QWidget):
    def __init__(self, parent=None, item=None, widget=None):
        super().__init__()

        self.parent = parent
        self.item = item
        self.widget = widget

        uic.loadUi("order_act.ui", self)

        self.change_btn.clicked.connect(self.get_change)

        self.del_btn.clicked.connect(self.get_del)

        self.load_data()

    def load_data(self):
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("select * from orders where order_id = %s", (self.widget.order_id,))
        data = cursor.fetchone()

        self.order_date_input.setText(str(data['order_date']))
        self.delivery_date_input.setText(str(data['delivery_date']))
        self.pickup_id_input.setText(str(data['pickup_id']))
        self.clinet_id_input.setText(str(data['client_id']))
        self.code_input.setText(str(data['code']))
        self.status_input.setText(data['status'])

    def get_change(self):
        order_date = self.order_date_input.text()
        delivery_date = None
        if self.delivery_date_input.text() != "":
            delivery_date = self.delivery_date_input.text()
        pickup_id = self.pickup_id_input.text()
        client_id = self.clinet_id_input.text()
        code = self.code_input.text()
        status = self.status_input.text()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(update_order, (order_date, delivery_date, pickup_id, client_id, code, status, self.widget.order_id))
        connection.commit()

        QMessageBox.information(self, "Готово", f"Заказ с ID {self.widget.order_id} изменен")

        if self.parent:
            self.parent.load_orders()

        self.close()

    def get_del(self):
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("delete from orders where order_id = %s", (self.widget.order_id,))
        connection.commit()

        QMessageBox.information(self, "Готово", f"Заказ с ID {self.widget.order_id} удален")

        if self.parent:
            self.parent.load_orders()

        self.close()
