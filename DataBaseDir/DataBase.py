import sqlite3
import os
from config import Config


class Database:
    def __init__(self):
        self.db_path = os.path.join(Config.game_folder, 'definitions.db')
        self.init_database()

    def init_database(self):
        """Инициализация базы данных"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Создаем таблицу для хранения информации о таблицах
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tables_info (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    table_name TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    def create_table(self, table_name):
        """Создает новую таблицу для определений и проверок"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Добавляем запись в tables_info
            cursor.execute('INSERT OR IGNORE INTO tables_info (table_name) VALUES (?)', (table_name,))

            # Создаем саму таблицу
            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    definition TEXT NOT NULL,
                    verification TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    def get_all_tables(self):
        """Возвращает список всех таблиц"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT table_name FROM tables_info ORDER BY created_at DESC')
            return [row[0] for row in cursor.fetchall()]

    def insert_definition(self, table_name, definition, verification):
        """Добавляет определение и проверку в таблицу"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''
                INSERT INTO {table_name} (definition, verification) VALUES (?, ?)
            ''', (definition, verification))
            conn.commit()

    def get_all_definitions(self, table_name):
        """Возвращает все определения и проверки из таблицы"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f'SELECT id, definition, verification FROM {table_name} ORDER BY created_at DESC')
            return cursor.fetchall()

    def update_definition(self, table_name, definition_id, definition, verification):
        """Обновляет определение и проверку"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f'''
                UPDATE {table_name} SET definition = ?, verification = ? WHERE id = ?
            ''', (definition, verification, definition_id))
            conn.commit()

    def delete_definition(self, table_name, definition_id):
        """Удаляет определение"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f'DELETE FROM {table_name} WHERE id = ?', (definition_id,))
            conn.commit()

    def delete_table(self, table_name):
        """Удаляет таблицу"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f'DROP TABLE IF EXISTS {table_name}')
            cursor.execute('DELETE FROM tables_info WHERE table_name = ?', (table_name,))
            conn.commit()


# Создаем глобальный экземпляр базы данных
db = Database()