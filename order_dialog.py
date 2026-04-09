from PyQt5.QtWidgets import (QDialog, QFormLayout, QLineEdit, QComboBox, 
                             QDateEdit, QDialogButtonBox, QMessageBox)
from PyQt5.QtCore import QDate
import sqlite3

class OrderDialog(QDialog):
    def __init__(self, parent=None, order_id=None):
        super().__init__(parent)
        self.order_id = order_id
        
        self.setWindowTitle('Добавление заказа' if order_id is None else 'Редактирование заказа')
        self.setModal(True)
        self.setMinimumWidth(400)
        
        self.setup_ui()
        
        if order_id is not None:
            self.load_order_data()
        else:
            self.generate_article()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        layout = QFormLayout(self)
        
        # Артикул
        self.article_edit = QLineEdit()
        self.article_edit.setPlaceholderText('Автоматически')
        layout.addRow('Артикул:', self.article_edit)
        
        # Статус
        self.status_combo = QComboBox()
        self.load_statuses()
        layout.addRow('Статус:', self.status_combo)
        
        # Адрес выдачи
        self.address_edit = QLineEdit()
        self.address_edit.setPlaceholderText('Введите адрес пункта выдачи')
        layout.addRow('Адрес выдачи:', self.address_edit)
        
        # Дата заказа
        self.order_date = QDateEdit()
        self.order_date.setDate(QDate.currentDate())
        self.order_date.setCalendarPopup(True)
        layout.addRow('Дата заказа:', self.order_date)
        
        # Дата выдачи
        self.pickup_date = QDateEdit()
        self.pickup_date.setDate(QDate.currentDate().addDays(3))
        self.pickup_date.setCalendarPopup(True)
        layout.addRow('Дата выдачи:', self.pickup_date)
        
        # Клиент (только для админа при создании)
        if self.order_id is None:
            self.client_combo = QComboBox()
            self.load_clients()
            layout.addRow('Клиент:', self.client_combo)
        
        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save_order)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
    
    def load_statuses(self):
        """Загрузка статусов заказов"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM OrderStatus ORDER BY id")
            for status_id, name in cursor.fetchall():
                self.status_combo.addItem(name, status_id)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки статусов: {e}')
    
    def load_clients(self):
        """Загрузка списка клиентов"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, full_name FROM User WHERE role_id=2 ORDER BY full_name")
            for user_id, name in cursor.fetchall():
                self.client_combo.addItem(name, user_id)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки клиентов: {e}')
    
    def generate_article(self):
        """Генерация артикула заказа"""
        import time
        article = f"ORD-{int(time.time())}"
        self.article_edit.setText(article)
    
    def load_order_data(self):
        """Загрузка данных заказа для редактирования"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT article, status_id, pickup_address, order_date, pickup_date
                FROM "Order" WHERE id=?
            ''', (self.order_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                self.article_edit.setText(row[0])
                self.status_combo.setCurrentIndex(self.status_combo.findData(row[1]))
                self.address_edit.setText(row[2])
                self.order_date.setDate(QDate.fromString(row[3], 'yyyy-MM-dd'))
                if row[4]:
                    self.pickup_date.setDate(QDate.fromString(row[4], 'yyyy-MM-dd'))
                
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки данных заказа: {e}')
    
    def save_order(self):
        """Сохранение заказа"""
        # Валидация
        if not self.address_edit.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Укажите адрес выдачи')
            return
        
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            
            if self.order_id is None:
                # Новый заказ
                user_id = self.client_combo.currentData()
                article = self.article_edit.text().strip()
                
                # Проверка уникальности артикула
                cursor.execute('SELECT id FROM "Order" WHERE article=?', (article,))
                if cursor.fetchone():
                    self.generate_article()
                    article = self.article_edit.text()
                
                cursor.execute('''
                    INSERT INTO "Order" 
                    (article, user_id, status_id, pickup_address, order_date, pickup_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    article,
                    user_id,
                    self.status_combo.currentData(),
                    self.address_edit.text().strip(),
                    self.order_date.date().toString('yyyy-MM-dd'),
                    self.pickup_date.date().toString('yyyy-MM-dd')
                ))
            else:
                # Обновление существующего
                cursor.execute('''
                    UPDATE "Order" SET
                        status_id=?,
                        pickup_address=?,
                        pickup_date=?
                    WHERE id=?
                ''', (
                    self.status_combo.currentData(),
                    self.address_edit.text().strip(),
                    self.pickup_date.date().toString('yyyy-MM-dd'),
                    self.order_id
                ))
            
            conn.commit()
            conn.close()
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка сохранения: {str(e)}')