# -*- coding: utf-8 -*-
from PyQt5.QtWidgets import (QDialog, QFormLayout, QLineEdit, QComboBox, 
                             QTextEdit, QSpinBox, QDoubleSpinBox, QPushButton, 
                             QFileDialog, QLabel, QHBoxLayout, QVBoxLayout,
                             QMessageBox, QDialogButtonBox, QWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
import sqlite3
import os
import shutil
import time

class ProductDialog(QDialog):
    def __init__(self, parent=None, product_id=None):
        super().__init__(parent)
        self.product_id = product_id
        self.temp_image_path = None
        self.original_image_path = None
        
        self.setWindowTitle('Добавление товара' if product_id is None else 'Редактирование товара')
        self.setModal(True)
        self.setMinimumWidth(600)
        self.setMinimumHeight(700)
        
        self.setup_ui()
        
        if product_id is not None:
            self.load_product_data()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        main_layout = QVBoxLayout(self)
        
        # Форма
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setSpacing(10)
        
        # ID (только для чтения)
        self.id_edit = QLineEdit()
        self.id_edit.setReadOnly(True)
        if self.product_id is not None:
            form_layout.addRow('ID:', self.id_edit)
        
        # Наименование
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('Введите наименование товара')
        form_layout.addRow('Наименование*:', self.name_edit)
        
        # Категория
        self.category_combo = QComboBox()
        self.load_categories()
        form_layout.addRow('Категория*:', self.category_combo)
        
        # Описание
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText('Введите описание товара')
        self.desc_edit.setMaximumHeight(100)
        form_layout.addRow('Описание:', self.desc_edit)
        
        # Производитель
        self.manufacturer_combo = QComboBox()
        self.load_manufacturers()
        form_layout.addRow('Производитель*:', self.manufacturer_combo)
        
        # Поставщик
        self.supplier_combo = QComboBox()
        self.supplier_combo.setEditable(True)
        self.load_suppliers()
        form_layout.addRow('Поставщик*:', self.supplier_combo)
        
        # Цена
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0.01, 999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setSuffix(' ₽')
        form_layout.addRow('Цена*:', self.price_spin)
        
        # Единица измерения
        self.unit_edit = QLineEdit()
        self.unit_edit.setPlaceholderText('например: пара, шт.')
        form_layout.addRow('Ед. измерения*:', self.unit_edit)
        
        # Количество
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(0, 999999)
        form_layout.addRow('Количество*:', self.quantity_spin)
        
        # Скидка
        self.discount_spin = QSpinBox()
        self.discount_spin.setRange(0, 100)
        self.discount_spin.setSuffix(' %')
        form_layout.addRow('Скидка:', self.discount_spin)
        
        main_layout.addWidget(form_widget)
        
        # Фото
        self.setup_photo_section(main_layout)
        
        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save_product)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)
    
    def setup_photo_section(self, parent_layout):
        """Секция с фото"""
        photo_label = QLabel('Фото товара:')
        parent_layout.addWidget(photo_label)
        
        photo_widget = QWidget()
        photo_layout = QHBoxLayout(photo_widget)
        
        # Предпросмотр фото
        self.photo_label = QLabel()
        self.photo_label.setFixedSize(300, 200)
        self.photo_label.setStyleSheet('border: 1px solid gray; background-color: #f0f0f0;')
        self.photo_label.setAlignment(Qt.AlignCenter)
        self.photo_label.setText('Нет фото')
        
        # Кнопки управления фото
        btn_widget = QWidget()
        btn_layout = QVBoxLayout(btn_widget)
        
        select_btn = QPushButton('📁 Выбрать фото')
        select_btn.clicked.connect(self.select_photo)
        
        clear_btn = QPushButton('🗑️ Очистить')
        clear_btn.clicked.connect(self.clear_photo)
        
        btn_layout.addWidget(select_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addStretch()
        
        photo_layout.addWidget(self.photo_label)
        photo_layout.addWidget(btn_widget)
        
        parent_layout.addWidget(photo_widget)
        
        # Загрузка заглушки
        self.load_placeholder()
    
    def load_placeholder(self):
        """Загрузка изображения-заглушки"""
        placeholder_path = os.path.join('resources', 'picture.png')
        if os.path.exists(placeholder_path):
            pixmap = QPixmap(placeholder_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(300, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.photo_label.setPixmap(pixmap)
                self.photo_label.setText('')
    
    def load_categories(self):
        """Загрузка категорий"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Category ORDER BY name")
            for cat_id, name in cursor.fetchall():
                self.category_combo.addItem(name, cat_id)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки категорий: {e}')
    
    def load_manufacturers(self):
        """Загрузка производителей"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Manufacturer ORDER BY name")
            for man_id, name in cursor.fetchall():
                self.manufacturer_combo.addItem(name, man_id)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки производителей: {e}')
    
    def load_suppliers(self):
        """Загрузка поставщиков"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Supplier ORDER BY name")
            for sup_id, name in cursor.fetchall():
                self.supplier_combo.addItem(name, sup_id)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки поставщиков: {e}')
    
    def select_photo(self):
        """Выбор фото"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 'Выбрать изображение', '',
            'Images (*.png *.jpg *.jpeg *.bmp)'
        )
        
        if file_path:
            try:
                # Загружаем изображение через QPixmap
                pixmap = QPixmap(file_path)
                
                if pixmap.isNull():
                    raise Exception("Не удалось загрузить изображение")
                
                # Масштабируем до 300x200
                scaled_pixmap = pixmap.scaled(300, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                
                # Сохраняем во временную папку
                temp_dir = os.path.join('images', 'temp')
                os.makedirs(temp_dir, exist_ok=True)
                
                temp_filename = f"temp_{int(time.time())}.jpg"
                self.temp_image_path = os.path.join(temp_dir, temp_filename)
                
                # Сохраняем через Qt
                scaled_pixmap.save(self.temp_image_path, 'JPEG', 85)
                
                # Отображаем
                self.photo_label.setPixmap(scaled_pixmap)
                self.photo_label.setText('')
                
            except Exception as e:
                QMessageBox.warning(self, 'Ошибка', f'Не удалось загрузить изображение: {e}')
    
    def clear_photo(self):
        """Очистка фото"""
        if self.temp_image_path and os.path.exists(self.temp_image_path):
            try:
                os.remove(self.temp_image_path)
            except:
                pass
        self.temp_image_path = None
        self.load_placeholder()
    
    def load_product_data(self):
        """Загрузка данных товара для редактирования"""
        try:
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT name, description, category_id, manufacturer_id, supplier_id,
                       price, unit, quantity, discount, image_path
                FROM Product WHERE id=?
            ''', (self.product_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                self.id_edit.setText(str(self.product_id))
                self.name_edit.setText(row[0])
                self.desc_edit.setPlainText(row[1] if row[1] else '')
                
                # Категория
                index = self.category_combo.findData(row[2])
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
                
                # Производитель
                index = self.manufacturer_combo.findData(row[3])
                if index >= 0:
                    self.manufacturer_combo.setCurrentIndex(index)
                
                # Поставщик
                index = self.supplier_combo.findData(row[4])
                if index >= 0:
                    self.supplier_combo.setCurrentIndex(index)
                else:
                    # Найти имя поставщика по ID
                    conn2 = sqlite3.connect('shoe_shop.db')
                    cursor2 = conn2.cursor()
                    cursor2.execute("SELECT name FROM Supplier WHERE id=?", (row[4],))
                    sup_row = cursor2.fetchone()
                    conn2.close()
                    if sup_row:
                        self.supplier_combo.setCurrentText(sup_row[0])
                
                self.price_spin.setValue(row[5])
                self.unit_edit.setText(row[6])
                self.quantity_spin.setValue(row[7])
                self.discount_spin.setValue(row[8])
                
                # Фото
                self.original_image_path = row[9]
                if self.original_image_path and os.path.exists(self.original_image_path):
                    pixmap = QPixmap(self.original_image_path)
                    if not pixmap.isNull():
                        pixmap = pixmap.scaled(300, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                        self.photo_label.setPixmap(pixmap)
                        self.photo_label.setText('')
                
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки данных товара: {e}')
    
    def save_product(self):
        """Сохранение товара"""
        # Валидация
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Введите наименование товара')
            return
        
        if self.category_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите категорию')
            return
        
        if self.manufacturer_combo.currentIndex() < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите производителя')
            return
        
        if not self.supplier_combo.currentText().strip():
            QMessageBox.warning(self, 'Ошибка', 'Укажите поставщика')
            return
        
        if not self.unit_edit.text().strip():
            QMessageBox.warning(self, 'Ошибка', 'Укажите единицу измерения')
            return
        
        try:
            # Обработка поставщика
            supplier_id = self.supplier_combo.currentData()
            supplier_name = self.supplier_combo.currentText().strip()
            
            if supplier_id is None and supplier_name:
                # Добавляем нового поставщика
                conn = sqlite3.connect('shoe_shop.db')
                cursor = conn.cursor()
                cursor.execute("INSERT OR IGNORE INTO Supplier (name) VALUES (?)", (supplier_name,))
                conn.commit()
                supplier_id = cursor.lastrowid
                conn.close()
            else:
                supplier_id = self.supplier_combo.currentData()
            
            # Обработка фото
            final_image_path = self.original_image_path
            
            if self.temp_image_path:
                # Удаляем старое фото
                if self.original_image_path and os.path.exists(self.original_image_path):
                    if 'resources/picture.png' not in self.original_image_path:
                        try:
                            os.remove(self.original_image_path)
                        except:
                            pass
                
                # Сохраняем новое фото
                dest_dir = os.path.join('images', 'products')
                os.makedirs(dest_dir, exist_ok=True)
                
                filename = f"product_{int(time.time())}.jpg"
                final_image_path = os.path.join(dest_dir, filename)
                shutil.move(self.temp_image_path, final_image_path)
            
            if not final_image_path:
                final_image_path = os.path.join('resources', 'picture.png')
            
            # Сохранение в БД
            conn = sqlite3.connect('shoe_shop.db')
            cursor = conn.cursor()
            
            if self.product_id is None:
                # Добавление
                cursor.execute('''
                    INSERT INTO Product 
                    (name, description, category_id, manufacturer_id, supplier_id,
                     price, unit, quantity, discount, image_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    self.name_edit.text().strip(),
                    self.desc_edit.toPlainText().strip(),
                    self.category_combo.currentData(),
                    self.manufacturer_combo.currentData(),
                    supplier_id,
                    self.price_spin.value(),
                    self.unit_edit.text().strip(),
                    self.quantity_spin.value(),
                    self.discount_spin.value(),
                    final_image_path
                ))
            else:
                # Обновление
                cursor.execute('''
                    UPDATE Product SET 
                        name=?, description=?, category_id=?, manufacturer_id=?, supplier_id=?,
                        price=?, unit=?, quantity=?, discount=?, image_path=?
                    WHERE id=?
                ''', (
                    self.name_edit.text().strip(),
                    self.desc_edit.toPlainText().strip(),
                    self.category_combo.currentData(),
                    self.manufacturer_combo.currentData(),
                    supplier_id,
                    self.price_spin.value(),
                    self.unit_edit.text().strip(),
                    self.quantity_spin.value(),
                    self.discount_spin.value(),
                    final_image_path,
                    self.product_id
                ))
            
            conn.commit()
            conn.close()
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка сохранения: {str(e)}')