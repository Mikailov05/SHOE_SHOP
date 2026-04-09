-- Создание таблиц
CREATE TABLE IF NOT EXISTS "Role" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

INSERT OR IGNORE INTO "Role" (name) VALUES ('Гость'), ('Клиент'), ('Менеджер'), ('Администратор');

CREATE TABLE IF NOT EXISTS "User" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role_id INTEGER NOT NULL,
    FOREIGN KEY (role_id) REFERENCES "Role"(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS "Category" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS "Manufacturer" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS "Supplier" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS "Product" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    category_id INTEGER NOT NULL,
    manufacturer_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    unit TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    discount INTEGER DEFAULT 0,
    image_path TEXT,
    FOREIGN KEY (category_id) REFERENCES "Category"(id),
    FOREIGN KEY (manufacturer_id) REFERENCES "Manufacturer"(id),
    FOREIGN KEY (supplier_id) REFERENCES "Supplier"(id)
);

CREATE TABLE IF NOT EXISTS "OrderStatus" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

INSERT OR IGNORE INTO "OrderStatus" (name) VALUES ('Новый'), ('В обработке'), ('Готов к выдаче'), ('Выдан'), ('Отменён');

CREATE TABLE IF NOT EXISTS "Order" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    status_id INTEGER NOT NULL,
    pickup_address TEXT NOT NULL,
    order_date DATE NOT NULL,
    pickup_date DATE,
    FOREIGN KEY (user_id) REFERENCES "User"(id),
    FOREIGN KEY (status_id) REFERENCES "OrderStatus"(id)
);

CREATE TABLE IF NOT EXISTS "OrderItem" (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES "Order"(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES "Product"(id) ON DELETE RESTRICT
);

-- Тестовые данные
INSERT OR IGNORE INTO "User" (login, password, full_name, role_id) VALUES 
('admin', 'admin123', 'Иванов Иван Иванович', 4),
('manager', 'manager123', 'Петров Петр Петрович', 3),
('client', 'client123', 'Сидорова Анна Сергеевна', 2);

INSERT OR IGNORE INTO "Category" (name) VALUES 
('Мужская обувь'), ('Женская обувь'), ('Детская обувь'), ('Спортивная обувь');

INSERT OR IGNORE INTO "Manufacturer" (name) VALUES 
('Nike'), ('Adidas'), ('Puma'), ('Ecco'), ('Reebok');

INSERT OR IGNORE INTO "Supplier" (name) VALUES 
('ООО СпортТовары'), ('ИП Иванов'), ('ООО ОбувьОпт'), ('ЗАО Мода');

INSERT OR IGNORE INTO "Product" (name, description, category_id, manufacturer_id, supplier_id, price, unit, quantity, discount, image_path) VALUES 
('Кроссовки Air Max', 'Удобные кроссовки для бега', 4, 1, 1, 8999.99, 'пара', 25, 10, 'resources/picture.png'),
('Туфли классические', 'Черные туфли из натуральной кожи', 1, 4, 2, 12999.50, 'пара', 10, 5, 'resources/picture.png'),
('Босоножки летние', 'Легкие босоножки на плоской подошве', 2, 2, 3, 4599.00, 'пара', 0, 20, 'resources/picture.png'),
('Сапоги зимние', 'Утепленные сапоги с мехом', 2, 3, 4, 15999.99, 'пара', 8, 15, 'resources/picture.png'),
('Кеды детские', 'Яркие кеды для активных игр', 3, 5, 1, 3599.00, 'пара', 30, 25, 'resources/picture.png');