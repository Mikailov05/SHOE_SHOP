from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QPushButton, 
                             QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
import sqlite3
import os
from order_dialog import OrderDialog

class OrdersWindow(QMainWindow):
    def __init__(self, parent=None, user_id=None, role_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.role_id = role_id
        
        self.setWindowTitle('Управление заказами')
        self.resize(900, 600)
        
        # Иконка
        icon_path = os.path.join('resources', 'logo.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Панель действий
        self.setup_action_panel(layout)
        
        # Таблица заказов
        self.setup_table(layout)
        
        # Загрузка данных
        self.load_orders()
    
    def setup_action_panel(self, layout):
        """Панель с кнопками"""
        action_widget = QWidget()
        action_layout = QHBoxLayout(action_widget)
        
        # Кнопки для администратора
        if self.role_id == 4:
            add_btn = QPushButton('➕ Добавить заказ')
            add_btn.clicked.connect(self.add_order)
            add_btn.setMinimumHeight(35)
            action_layout.addWidget(add_btn)
            
            delete_btn = QPushButton('❌ Удалить заказ')
            delete_btn.clicked.connect(self.delete_order)
            delete_btn.setMinimumHeight(35)
            action_layout.addWidget(delete_btn)
        
        # Кнопка обновления
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_orders)
        refresh_btn.setMinimumHeight(35)
        action_layout.addWidget(refresh_btn)
        
        action_layout.addStretch()
        layout.addWidget(action_widget)
    
    def setup_table(self, layout):
        """Настройка таблицы заказов"""
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Артикул', 'Статус', 'Адрес выдачи', 
            'Дата заказа', 'Дата выдачи', 'Клиент'
        ])
        
        # Настройка колонок
        for i in range(7):
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.Stretch)
        
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        
        # Двойной клик для редактирования (только админ)
        if self.role_id == 4:
            self.table.cellDoubleClicked.connect(self.edit_order)
        
        layout.addWidget(self.table)
    
    def load_orders(self):
        """Загрузка заказов из БД"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            
            query = '''
                SELECT o.id, o.article, os.name, o.pickup_address, 
                       o.order_date, o.pickup_date, u.full_name
                FROM "Order" o
                JOIN OrderStatus os ON o.status_id = os.id
                JOIN User u ON o.user_id = u.id
            '''
            
            # Клиент видит только свои заказы
            if self.role_id == 2:
                query += ' WHERE o.user_id = ?'
                cursor.execute(query, (self.user_id,))
            else:
                cursor.execute(query)
            
            rows = cursor.fetchall()
            conn.close()
            
            self.table.setRowCount(len(rows))
            
            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else 'Не указана')
                    if j == 0:
                        item.setData(Qt.UserRole, row[0])  # ID заказа
                    self.table.setItem(i, j, item)
                    
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки заказов: {str(e)}')
    
    def add_order(self):
        """Добавление нового заказа"""
        dialog = OrderDialog(self)
        if dialog.exec_():
            self.load_orders()
            QMessageBox.information(self, 'Успех', 'Заказ успешно добавлен')
    
    def edit_order(self, row, col):
        """Редактирование заказа"""
        order_id = self.table.item(row, 0).data(Qt.UserRole)
        dialog = OrderDialog(self, order_id)
        if dialog.exec_():
            self.load_orders()
            QMessageBox.information(self, 'Успех', 'Заказ успешно обновлен')
    
    def delete_order(self):
        """Удаление заказа"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите заказ для удаления')
            return
        
        order_id = self.table.item(selected, 0).data(Qt.UserRole)
        order_article = self.table.item(selected, 1).text()
        
        # Подтверждение
        reply = QMessageBox.question(
            self, 'Подтверждение',
            f'Вы уверены, что хотите удалить заказ №{order_article}?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                conn = sqlite3.connect('shoe_shop.db')
                cursor = conn.cursor()
                cursor.execute('DELETE FROM "Order" WHERE id=?', (order_id,))
                conn.commit()
                conn.close()
                
                self.load_orders()
                QMessageBox.information(self, 'Успех', 'Заказ успешно удален')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Ошибка удаления: {str(e)}')