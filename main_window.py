from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QPushButton, 
                             QLabel, QHeaderView, QMessageBox, QLineEdit, 
                             QComboBox, QApplication)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QColor, QPixmap, QIcon, QFont
import sqlite3
import os
from product_dialog import ProductDialog
from orders_window import OrdersWindow

class MainWindow(QMainWindow):
    def __init__(self, user_id, full_name, role_id):
        super().__init__()
        self.user_id = user_id
        self.full_name = full_name
        self.role_id = role_id  # 1-Гость, 2-Клиент, 3-Менеджер, 4-Администратор
        
        self.setWindowTitle(f'Список товаров - {full_name}')
        self.resize(1200, 700)
        
        # Установка иконки
        icon_path = os.path.join('resources', 'logo.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Верхняя панель
        self.setup_top_panel(layout)
        
        # Панель фильтрации (только для менеджера и админа)
        if self.role_id >= 3:
            self.setup_filter_panel(layout)
        
        # Панель действий
        self.setup_action_panel(layout)
        
        # Таблица товаров
        self.setup_table(layout)
        
        # Загрузка данных
        self.load_products()
    
    def setup_top_panel(self, layout):
        """Верхняя панель с информацией о пользователе и кнопкой выхода"""
        top_widget = QWidget()
        top_layout = QHBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)
        
        # Логотип
        logo_label = QLabel()
        logo_path = os.path.join('resources', 'logo.png')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(pixmap)
        top_layout.addWidget(logo_label)
        
        # Информация о пользователе
        role_names = {1: 'Гость', 2: 'Клиент', 3: 'Менеджер', 4: 'Администратор'}
        user_info = QLabel(f'Пользователь: {self.full_name} ({role_names.get(self.role_id, "")})')
        user_info.setStyleSheet('font-size: 12px; font-weight: bold; margin-left: 10px;')
        top_layout.addWidget(user_info)
        
        top_layout.addStretch()
        
        # Кнопка выхода
        logout_btn = QPushButton('Выход')
        logout_btn.clicked.connect(self.logout)
        logout_btn.setMinimumWidth(80)
        top_layout.addWidget(logout_btn)
        
        layout.addWidget(top_widget)
    
    def setup_filter_panel(self, layout):
        """Панель поиска и фильтрации"""
        filter_widget = QWidget()
        filter_layout = QHBoxLayout(filter_widget)
        filter_layout.setContentsMargins(0, 10, 0, 10)
        
        # Поиск
        filter_layout.addWidget(QLabel('Поиск:'))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('Введите текст для поиска...')
        self.search_edit.textChanged.connect(self.apply_filters)
        filter_layout.addWidget(self.search_edit)
        
        # Фильтр по поставщику
        filter_layout.addWidget(QLabel('Поставщик:'))
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem('Все поставщики')
        self.load_suppliers_to_combo()
        self.supplier_combo.currentIndexChanged.connect(self.apply_filters)
        filter_layout.addWidget(self.supplier_combo)
        
        # Сортировка
        filter_layout.addWidget(QLabel('Сортировка:'))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['Без сортировки', 'Кол-во ↑', 'Кол-во ↓'])
        self.sort_combo.currentIndexChanged.connect(self.apply_filters)
        filter_layout.addWidget(self.sort_combo)
        
        layout.addWidget(filter_widget)
    
    def setup_action_panel(self, layout):
        """Панель с кнопками действий"""
        action_widget = QWidget()
        action_layout = QHBoxLayout(action_widget)
        action_layout.setContentsMargins(0, 0, 0, 10)
        
        # Кнопки для администратора
        if self.role_id == 4:
            add_btn = QPushButton('➕ Добавить товар')
            add_btn.clicked.connect(self.add_product)
            add_btn.setMinimumHeight(35)
            action_layout.addWidget(add_btn)
            
            delete_btn = QPushButton('❌ Удалить товар')
            delete_btn.clicked.connect(self.delete_product)
            delete_btn.setMinimumHeight(35)
            action_layout.addWidget(delete_btn)
        
        # Кнопка Заказы для менеджера и админа
        if self.role_id >= 3:
            orders_btn = QPushButton('📋 Заказы')
            orders_btn.clicked.connect(self.show_orders)
            orders_btn.setMinimumHeight(35)
            action_layout.addWidget(orders_btn)
        
        action_layout.addStretch()
        layout.addWidget(action_widget)
    
    def setup_table(self, layout):
        """Настройка таблицы товаров"""
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'Фото', 'Наименование', 'Категория', 'Описание', 
            'Производитель', 'Поставщик', 'Цена', 'Ед.изм', 'Кол-во', 'Скидка'
        ])
        
        # Настройка колонок
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 120)
        for i in range(1, 10):
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.Stretch)
        
        self.table.verticalHeader().setDefaultSectionSize(100)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        
        # Двойной клик для редактирования (только админ)
        if self.role_id == 4:
            self.table.cellDoubleClicked.connect(self.edit_product)
        
        layout.addWidget(self.table)
    
    def load_suppliers_to_combo(self):
        """Загрузка поставщиков в выпадающий список"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Supplier ORDER BY name")
            for sup_id, sup_name in cursor.fetchall():
                self.supplier_combo.addItem(sup_name, sup_id)
            conn.close()
        except Exception as e:
            print(f"Ошибка загрузки поставщиков: {e}")
    
    def apply_filters(self):
        """Применение фильтров, поиска и сортировки"""
        conditions = []
        params = []
        
        # Поиск
        search_text = self.search_edit.text().strip() if hasattr(self, 'search_edit') else ''
        if search_text:
            conditions.append(
                '''(p.name LIKE ? OR p.description LIKE ? OR 
                   m.name LIKE ? OR c.name LIKE ? OR s.name LIKE ?)'''
            )
            like = f'%{search_text}%'
            params.extend([like, like, like, like, like])
        
        # Фильтр по поставщику
        if hasattr(self, 'supplier_combo') and self.supplier_combo.currentIndex() > 0:
            sup_id = self.supplier_combo.currentData()
            conditions.append('p.supplier_id = ?')
            params.append(sup_id)
        
        # Сортировка
        order_by = ''
        if hasattr(self, 'sort_combo'):
            sort_index = self.sort_combo.currentIndex()
            if sort_index == 1:
                order_by = ' ORDER BY p.quantity ASC'
            elif sort_index == 2:
                order_by = ' ORDER BY p.quantity DESC'
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        self.load_products(where_clause, params, order_by)
    
    def load_products(self, where_clause='1=1', params=(), order_by=''):
        """Загрузка товаров из БД"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            
            query = f'''
                SELECT p.id, p.name, c.name, p.description, m.name, s.name,
                       p.price, p.unit, p.quantity, p.discount, p.image_path
                FROM Product p
                JOIN Category c ON p.category_id = c.id
                JOIN Manufacturer m ON p.manufacturer_id = m.id
                JOIN Supplier s ON p.supplier_id = s.id
                WHERE {where_clause}
                {order_by}
            '''
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            self.table.setRowCount(len(rows))
            
            for i, row in enumerate(rows):
                product_id = row[0]
                
                # Фото
                image_path = row[10] if row[10] and os.path.exists(row[10]) else os.path.join('resources', 'picture.png')
                pixmap = QPixmap(image_path)
                if not pixmap.isNull():
                    pixmap = pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                
                img_label = QLabel()
                img_label.setPixmap(pixmap)
                img_label.setAlignment(Qt.AlignCenter)
                self.table.setCellWidget(i, 0, img_label)
                
                # Данные
                for j in range(1, 9):
                    value = row[j]
                    item = QTableWidgetItem(str(value) if value is not None else '')
                    item.setData(Qt.UserRole, product_id)
                    self.table.setItem(i, j, item)
                
                # Скидка
                discount_item = QTableWidgetItem(f"{row[9]}%")
                discount_item.setData(Qt.UserRole, product_id)
                self.table.setItem(i, 9, discount_item)
                
                # Подсветка строки
                self.highlight_row(i, row[9], row[8])
                
                # Форматирование цены
                self.format_price(i, row[6], row[9])
                
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки товаров: {str(e)}')
    
    def highlight_row(self, row, discount, quantity):
        """Подсветка строки в зависимости от скидки и наличия"""
        color = None
        if quantity == 0:
            color = QColor(173, 216, 230)  # голубой
        elif discount > 15:
            color = QColor(46, 139, 87)  # #2E8B57
        
        if color:
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(color)
                widget = self.table.cellWidget(row, col)
                if widget:
                    widget.setStyleSheet(f"background-color: {color.name()};")
    
    def format_price(self, row, price, discount):
        """Форматирование цены с учетом скидки"""
        item = self.table.item(row, 6)
        if discount > 0:
            new_price = price * (1 - discount / 100)
            item.setText(f'{price:.2f} ₽ → {new_price:.2f} ₽')
            item.setForeground(QColor(255, 0, 0))  # красный
            
            # Зачеркивание
            font = item.font()
            font.setStrikeOut(True)
            item.setFont(font)
        else:
            item.setText(f'{price:.2f} ₽')
    
    def add_product(self):
        """Добавление нового товара"""
        dialog = ProductDialog(self)
        if dialog.exec_():
            self.apply_filters()
            QMessageBox.information(self, 'Успех', 'Товар успешно добавлен')
    
    def edit_product(self, row, col):
        """Редактирование товара"""
        product_id = self.table.item(row, 1).data(Qt.UserRole)
        dialog = ProductDialog(self, product_id)
        if dialog.exec_():
            self.apply_filters()
            QMessageBox.information(self, 'Успех', 'Товар успешно обновлен')
    
    def delete_product(self):
        """Удаление товара"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите товар для удаления')
            return
        
        product_id = self.table.item(selected, 1).data(Qt.UserRole)
        product_name = self.table.item(selected, 1).text()
        
        # Проверка использования в заказах
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM OrderItem WHERE product_id=?", (product_id,))
            if cursor.fetchone()[0] > 0:
                QMessageBox.critical(self, 'Ошибка', 'Нельзя удалить товар, так как он присутствует в заказах')
                conn.close()
                return
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка проверки: {str(e)}')
            return
        
        # Подтверждение
        reply = QMessageBox.question(
            self, 'Подтверждение',
            f'Вы уверены, что хотите удалить товар "{product_name}"?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                conn = sqlite3.connect('shoe_shop.db')
                cursor = conn.cursor()
                
                # Удаление фото
                cursor.execute("SELECT image_path FROM Product WHERE id=?", (product_id,))
                img_path = cursor.fetchone()[0]
                if img_path and os.path.exists(img_path) and 'resources/picture.png' not in img_path:
                    try:
                        os.remove(img_path)
                    except:
                        pass
                
                # Удаление товара
                cursor.execute("DELETE FROM Product WHERE id=?", (product_id,))
                conn.commit()
                conn.close()
                
                self.apply_filters()
                QMessageBox.information(self, 'Успех', 'Товар успешно удален')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', f'Ошибка удаления: {str(e)}')
    
    def show_orders(self):
        """Открытие окна заказов"""
        try:
            self.orders_window = OrdersWindow(self, self.user_id, self.role_id)
            self.orders_window.show()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось открыть окно заказов: {str(e)}')
    
    def logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(
            self, 'Выход',
            'Вы уверены, что хотите выйти?',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from auth import AuthWindow
            self.auth_window = AuthWindow()
            self.auth_window.show()
            self.close()