import sqlite3
import os
import csv

def init_database(db_path='shoe_shop.db'):
    """Создаёт базу данных и все таблицы из файла schema.sql"""
    db_exists = os.path.exists(db_path)
    
    conn = sqlite3.connect(db_path)
    
    if not db_exists:
        # Читаем и выполняем schema.sql
        schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        with open(schema_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        conn.executescript(sql_script)
        print(f"База данных создана из {schema_path}")
        
        # Импорт данных из CSV если есть
        import_csv_data(conn)
    else:
        print(f"База данных {db_path} уже существует")
    
    conn.close()
    return conn

def import_csv_data(conn):
    """Импорт данных из CSV файлов"""
    import_folder = os.path.join(os.path.dirname(__file__), 'import_data')
    
    # Словарь соответствия файлов и таблиц
    tables = {
        'users.csv': 'User',
        'categories.csv': 'Category',
        'manufacturers.csv': 'Manufacturer',
        'suppliers.csv': 'Supplier',
        'products.csv': 'Product'
    }
    
    cursor = conn.cursor()
    
    for filename, table in tables.items():
        filepath = os.path.join(import_folder, filename)
        if os.path.exists(filepath):
            print(f"Импорт {filename} в таблицу {table}...")
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    columns = reader.fieldnames
                    
                    if not columns:
                        print(f"  Пустой файл {filename}, пропускаем")
                        continue
                    
                    placeholders = ', '.join(['?' for _ in columns])
                    sql = f"INSERT OR IGNORE INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
                    
                    count = 0
                    for row in reader:
                        values = [row[col] for col in columns]
                        try:
                            cursor.execute(sql, values)
                            count += 1
                        except Exception as e:
                            print(f"  Ошибка при вставке строки: {e}")
                    
                    conn.commit()
                    print(f"  Импортировано {count} записей")
            except Exception as e:
                print(f"  Ошибка импорта {filename}: {e}")

def get_connection(db_path='shoe_shop.db'):
    """Возвращает соединение с БД"""
    return sqlite3.connect(db_path)

def execute_query(query, params=(), fetch_all=False, fetch_one=False):
    """Выполняет SQL запрос и возвращает результат"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query, params)
        if fetch_all:
            result = cursor.fetchall()
        elif fetch_one:
            result = cursor.fetchone()
        else:
            conn.commit()
            result = cursor.lastrowid
        return result
    except Exception as e:
        print(f"Ошибка SQL: {e}")
        raise e
    finally:
        conn.close()