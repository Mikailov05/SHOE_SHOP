from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLineEdit, QPushButton, 
                             QLabel, QMessageBox, QApplication)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
import sqlite3
import os
from main_window import MainWindow

class AuthWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Вход в систему - Обувной магазин')
        self.setFixedSize(350, 300)
        
        # Установка иконки
        icon_path = os.path.join('resources', 'logo.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Основной layout
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Логотип
        logo_label = QLabel()
        logo_path = os.path.join('resources', 'logo.png')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo_label)
        
        # Заголовок
        title = QLabel('Добро пожаловать!')
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('font-size: 16px; font-weight: bold; margin: 10px;')
        layout.addWidget(title)
        
        # Поля ввода
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText('Логин')
        self.login_edit.setMinimumHeight(30)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText('Пароль')
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(30)
        
        # Кнопки
        self.login_btn = QPushButton('Войти')
        self.login_btn.setMinimumHeight(35)
        self.login_btn.setStyleSheet('background-color: #4CAF50; color: white; font-weight: bold;')
        
        self.guest_btn = QPushButton('Продолжить как гость')
        self.guest_btn.setMinimumHeight(35)
        
        layout.addWidget(QLabel('Логин:'))
        layout.addWidget(self.login_edit)
        layout.addWidget(QLabel('Пароль:'))
        layout.addWidget(self.password_edit)
        layout.addWidget(self.login_btn)
        layout.addWidget(self.guest_btn)
        layout.addStretch()
        
        self.setLayout(layout)
        
        # Подключаем обработчики
        self.login_btn.clicked.connect(self.authenticate)
        self.guest_btn.clicked.connect(self.guest_mode)
        
        # Привязка Enter к кнопке входа
        self.password_edit.returnPressed.connect(self.authenticate)
    
    def authenticate(self):
        """Авторизация пользователя"""
        login = self.login_edit.text().strip()
        password = self.password_edit.text().strip()
        
        if not login or not password:
            QMessageBox.warning(self, 'Предупреждение', 'Введите логин и пароль')
            return
        
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, full_name, role_id FROM User WHERE login=? AND password=?", 
                (login, password)
            )
            user = cursor.fetchone()
            conn.close()
            
            if user:
                user_id, full_name, role_id = user
                self.open_main_window(user_id, full_name, role_id)
            else:
                QMessageBox.critical(self, 'Ошибка', 'Неверный логин или пароль')
                self.password_edit.clear()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка БД', f'Ошибка подключения к базе данных: {str(e)}')
    
    def guest_mode(self):
        """Вход как гость"""
        self.open_main_window(None, 'Гость', 1)
    
    def open_main_window(self, user_id, full_name, role_id):
        """Открывает главное окно приложения"""
        try:
            self.main_window = MainWindow(user_id, full_name, role_id)
            self.main_window.show()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось открыть главное окно: {str(e)}')