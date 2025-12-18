import sqlite3
import os
import csv
from datetime import datetime
from typing import List, Dict, Optional
import hashlib


class CarServiceDB:
    def __init__(self, db_name="car_service.db"):
        self.db_name = db_name
        self.init_database()

    def get_connection(self):
        """Создание соединения с БД с таймаутом"""
        conn = sqlite3.connect(self.db_name, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _hash_password(self, password: str) -> str:
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()

    def init_database(self):
        """Инициализация базы данных с индексами и проверками"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Таблица пользователей
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        role TEXT NOT NULL CHECK(role IN ('admin', 'master')),
                        full_name TEXT NOT NULL,
                        phone TEXT,
                        email TEXT,
                        created_at TEXT NOT NULL
                    )
                ''')

                # Основная таблица записей с привязкой к мастеру
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS service_records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fio TEXT NOT NULL,
                        car_brand TEXT NOT NULL,
                        car_model TEXT NOT NULL,
                        service TEXT NOT NULL,
                        date TEXT NOT NULL,
                        time TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        phone TEXT,
                        email TEXT,
                        status TEXT DEFAULT 'новый' CHECK(status IN ('новый', 'в работе', 'выполнен', 'отменен')),
                        notes TEXT,
                        master_id INTEGER DEFAULT NULL,
                        master_notes TEXT,
                        admin_notes TEXT,
                        FOREIGN KEY (master_id) REFERENCES users(id) ON DELETE SET NULL
                    )
                ''')

                # Таблица услуг
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS services (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        duration INTEGER DEFAULT 60,
                        price REAL DEFAULT 0.0,
                        emoji TEXT DEFAULT '🛠️'
                    )
                ''')

                # Таблица статистики
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS statistics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT NOT NULL,
                        total_records INTEGER DEFAULT 0,
                        completed INTEGER DEFAULT 0,
                        revenue REAL DEFAULT 0.0
                    )
                ''')

                # Создание индексов для ускорения поиска
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_fio ON service_records(fio)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON service_records(date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_brand ON service_records(car_brand)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON service_records(status)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_master ON service_records(master_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_role ON users(role)')

                # Заполняем таблицу услуг при первом запуске
                self._populate_default_services(cursor)

                conn.commit()
        except sqlite3.Error as e:
            print(f"Ошибка инициализации БД: {e}")

    def _populate_default_services(self, cursor):
        """Заполнение таблицы услуг по умолчанию"""
        default_services = [
            ("Регламентное ТО", 120, 5000.0, "🛢️"),
            ("Замена масла", 60, 2500.0, "⚙️"),
            ("Диагностика", 90, 3000.0, "🔍"),
            ("Ремонт ходовой", 180, 15000.0, "🚘"),
            ("Шиномонтаж", 60, 2000.0, "🌀"),
            ("Замена тормозов", 120, 8000.0, "🛑"),
            ("Кузовной ремонт", 240, 25000.0, "🔨"),
            ("Электрика", 120, 7000.0, "⚡"),
            ("Мойка и чистка", 60, 1500.0, "🧼"),
            ("Разное", 60, 1000.0, "🔧")
        ]

        for service in default_services:
            cursor.execute('''
                INSERT OR IGNORE INTO services (name, duration, price, emoji)
                VALUES (?, ?, ?, ?)
            ''', service)

    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                hashed_password = self._hash_password(password)

                cursor.execute('''
                    SELECT id, username, role, full_name, phone, email 
                    FROM users 
                    WHERE username = ? AND password = ?
                ''', (username, hashed_password))

                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Ошибка аутентификации: {e}")
            return None

    def register_user(self, username: str, password: str, role: str,
                      full_name: str, phone: str = "", email: str = "") -> bool:
        """Регистрация нового пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                hashed_password = self._hash_password(password)
                created_at = datetime.now().isoformat()

                cursor.execute('''
                    INSERT INTO users (username, password, role, full_name, phone, email, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (username, hashed_password, role, full_name, phone, email, created_at))

                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False  # Пользователь уже существует
        except sqlite3.Error as e:
            print(f"Ошибка регистрации: {e}")
            return False

    def get_all_users(self, role: str = None) -> List[Dict]:
        """Получение всех пользователей (с фильтром по роли)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                if role:
                    cursor.execute('''
                        SELECT id, username, role, full_name, phone, email, created_at
                        FROM users WHERE role = ? ORDER BY full_name
                    ''', (role,))
                else:
                    cursor.execute('''
                        SELECT id, username, role, full_name, phone, email, created_at
                        FROM users ORDER BY role, full_name
                    ''')

                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Ошибка получения пользователей: {e}")
            return []

    def add_record(self, fio: str, car_brand: str, car_model: str, service: str,
                   date: str, time: str, phone: str = "", email: str = "",
                   notes: str = "") -> Optional[int]:
        """Добавление новой записи на обслуживание с проверкой конфликтов"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Проверка на конфликт времени
                cursor.execute('''
                    SELECT COUNT(*) FROM service_records 
                    WHERE date = ? AND time = ? AND status NOT IN ('отменен', 'выполнен')
                ''', (date, time))

                if cursor.fetchone()[0] > 0:
                    return None  # Конфликт времени

                timestamp = datetime.now().isoformat()
                cursor.execute('''
                    INSERT INTO service_records 
                    (fio, car_brand, car_model, service, date, time, timestamp, phone, email, notes, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'новый')
                ''', (fio, car_brand, car_model, service, date, time, timestamp, phone, email, notes))

                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        except sqlite3.Error as e:
            print(f"Ошибка добавления записи: {e}")
            return None

    def get_all_records(self, status: str = None, master_id: int = None) -> List[Dict]:
        """Получение всех записей с фильтрами"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                query = '''
                    SELECT 
                        r.id, r.fio, r.car_brand, r.car_model, r.service, 
                        r.date, r.time, r.timestamp, r.phone, r.email, 
                        r.status, r.notes, r.master_id, r.master_notes,
                        u.full_name as master_name
                    FROM service_records r
                    LEFT JOIN users u ON r.master_id = u.id
                    WHERE 1=1
                '''
                params = []

                if status:
                    query += " AND r.status = ?"
                    params.append(status)
                elif status is not None and status == 'активные':
                    query += " AND r.status IN ('новый', 'в работе')"

                if master_id is not None:
                    query += " AND r.master_id = ?"
                    params.append(master_id)

                query += " ORDER BY r.date ASC, r.time ASC"

                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Ошибка получения записей: {e}")
            return []

    def get_record_by_id(self, record_id: int) -> Optional[Dict]:
        """Получение записи по ID"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        r.*, u.full_name as master_name
                    FROM service_records r
                    LEFT JOIN users u ON r.master_id = u.id
                    WHERE r.id = ?
                ''', (record_id,))

                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Ошибка получения записи: {e}")
            return None

    def update_record(self, record_id: int, **kwargs) -> bool:
        """Обновление записи"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
                values = list(kwargs.values())
                values.append(record_id)

                cursor.execute(f'''
                    UPDATE service_records 
                    SET {set_clause}
                    WHERE id = ?
                ''', values)

                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка обновления записи: {e}")
            return False

    def assign_to_master(self, record_id: int, master_id: int) -> bool:
        """Назначение записи мастеру"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE service_records 
                    SET master_id = ?, status = 'в работе'
                    WHERE id = ?
                ''', (master_id, record_id))

                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка назначения мастеру: {e}")
            return False

    def complete_record(self, record_id: int, master_notes: str = "") -> bool:
        """Отметка записи как выполненной"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE service_records 
                    SET status = 'выполнен', master_notes = ?
                    WHERE id = ?
                ''', (master_notes, record_id))

                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка завершения записи: {e}")
            return False

    def delete_record(self, record_id: int) -> bool:
        """Удаление записи по ID (мягкое удаление)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE service_records 
                    SET status = 'отменен'
                    WHERE id = ?
                ''', (record_id,))

                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка удаления записи: {e}")
            return False

    def get_today_records_count(self) -> int:
        """Получение количества записей на сегодня"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                today = datetime.now().strftime("%d.%m.%Y")
                cursor.execute('''
                    SELECT COUNT(*) FROM service_records 
                    WHERE date = ? AND status NOT IN ('отменен', 'выполнен')
                ''', (today,))

                return cursor.fetchone()[0]
        except sqlite3.Error:
            return 0

    def search_records(self, search_term: str) -> List[Dict]:
        """Поиск записей по ФИО, марке, модели или телефону"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                search_pattern = f'%{search_term}%'

                cursor.execute('''
                    SELECT 
                        r.id, r.fio, r.car_brand, r.car_model, r.service, 
                        r.date, r.time, r.phone, r.status, u.full_name as master_name
                    FROM service_records r
                    LEFT JOIN users u ON r.master_id = u.id
                    WHERE (r.fio LIKE ? OR r.car_brand LIKE ? OR 
                           r.car_model LIKE ? OR r.phone LIKE ?)
                    ORDER BY r.date ASC, r.time ASC
                ''', (search_pattern, search_pattern, search_pattern, search_pattern))

                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Ошибка поиска: {e}")
            return []

    def get_available_times(self, date: str) -> List[str]:
        """Получение доступного времени на указанную дату"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute('''
                    SELECT time FROM service_records 
                    WHERE date = ? AND status NOT IN ('отменен', 'выполнен')
                    ORDER BY time
                ''', (date,))

                busy_times = [row[0] for row in cursor.fetchall()]

                available = []
                for hour in range(9, 18):
                    time_str = f"{hour:02d}:00"
                    if time_str not in busy_times:
                        available.append(time_str)

                return available
        except sqlite3.Error:
            return []

    def get_statistics(self, start_date: str = None, end_date: str = None) -> Dict:
        """Получение статистики за период"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                query = '''
                    SELECT 
                        COUNT(*) as total,
                        SUM(CASE WHEN status = 'выполнен' THEN 1 ELSE 0 END) as completed,
                        SUM(CASE WHEN status = 'отменен' THEN 1 ELSE 0 END) as cancelled,
                        COUNT(DISTINCT car_brand) as unique_brands
                    FROM service_records
                    WHERE 1=1
                '''
                params = []

                if start_date:
                    query += " AND date >= ?"
                    params.append(start_date)

                if end_date:
                    query += " AND date <= ?"
                    params.append(end_date)

                cursor.execute(query, params)
                result = cursor.fetchone()
                return dict(result) if result else {"total": 0, "completed": 0, "cancelled": 0, "unique_brands": 0}
        except sqlite3.Error:
            return {"total": 0, "completed": 0, "cancelled": 0, "unique_brands": 0}

    def get_services(self) -> List[Dict]:
        """Получение списка услуг"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM services ORDER BY name')
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error:
            return []