import sys
import os
from database import init_database

def main():
    """Точка входа в приложение"""
    try:
        # Инициализация базы данных ДО создания QApplication
        print("Инициализация базы данных...")
        init_database()
        print("База данных готова")
        
        # Импортируем Qt ТОЛЬКО после инициализации БД
        from PyQt5.QtWidgets import QApplication, QMessageBox
        from PyQt5.QtGui import QIcon
        from auth import AuthWindow
        
        # Создаем приложение Qt
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # Установка иконки приложения
        icon_path = os.path.join('resources', 'logo.png')
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        
        # Открываем окно авторизации
        auth_window = AuthWindow()
        auth_window.show()
        
        print("Приложение запущено")
        sys.exit(app.exec_())
        
    except Exception as e:
        # Если Qt еще не создан, выводим ошибку в консоль
        print(f"Критическая ошибка: {str(e)}")
        
        # Пробуем показать диалог ошибки, если Qt доступен
        try:
            from PyQt5.QtWidgets import QApplication, QMessageBox
            app = QApplication.instance()
            if not app:
                app = QApplication(sys.argv)
            QMessageBox.critical(None, 'Критическая ошибка', 
                                f'Не удалось запустить приложение:\n{str(e)}')
        except:
            pass
        
        sys.exit(1)

if __name__ == '__main__':
    main()