from PyQt6 import uic
from PyQt6.QtWidgets import *
from db_connection import get_connection
from quarities import *
from client import Client
from manager import Manager
from admin import Admin

class Auth(QWidget):
    def __init__(self):
        super().__init__()

        uic.loadUi("auth.ui", self)

        self.login_btn.clicked.connect(self.get_login)

    def get_login(self):
        login = self.login_input.text()
        password = self.password_input.text()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(load_user, (login, password))
        user = cursor.fetchone()

        if user and user[0] == "Клиент":
            self.win = Client(self)
            self.win.show()
            self.hide()
        elif user and user[0] == "Менеджер":
            self.win = Manager(self)
            self.win.show()
            self.hide()
        elif user and user[0] == "Администратор":
            self.win = Admin(self)
            self.win.show()
            self.hide()
        else:
            QMessageBox.warning(self, "Ошибка", "Такого пользователя не существует")

