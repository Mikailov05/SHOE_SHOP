from PyQt5.QtGui import QPixmap, QPainter, QColor
from PyQt5.QtCore import Qt
import os

# Создаем папку resources если её нет
os.makedirs('resources', exist_ok=True)

# Создаем заглушку 300x200
pixmap = QPixmap(300, 200)
pixmap.fill(QColor(200, 200, 200))

# Рисуем текст
painter = QPainter(pixmap)
painter.setPen(QColor(100, 100, 100))
painter.drawText(pixmap.rect(), Qt.AlignCenter, "Нет фото")
painter.end()

# Сохраняем
pixmap.save('resources/picture.png')
print("Заглушка создана: resources/picture.png")