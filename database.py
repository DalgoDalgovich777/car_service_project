import sqlite3
import os
import csv
<<<<<<< HEAD
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import hashlib
import time
import threading
import queue


class ThreadSafeDB:
    """Потокобезопасная обертка для работы с SQLite"""

    def __init__(self, db_name="car_service.db"):
        self.db_name = db_name
        self.requests = queue.Queue()
        self.results = {}
        self.result_id = 0
        self.lock = threading.Lock()

        # Запускаем рабочий поток для работы с БД
        self.worker_thread = threading.Thread(target=self._db_worker, daemon=True)
        self.worker_thread.start()

        # Инициализируем БД
        self._execute_sync("init", self._init_database)

    def _init_database(self, cursor):
        """Инициализация базы данных"""
        # Таблица пользователей
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           username
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           password
                           TEXT
                           NOT
                           NULL,
                           role
                           TEXT
                           NOT
                           NULL
                           CHECK (
                           role
                           IN
                       (
                           'admin',
                           'master'
                       )),
                           full_name TEXT NOT NULL,
                           phone TEXT,
                           email TEXT,
                           created_at TEXT NOT NULL,
                           is_available INTEGER DEFAULT 1
                           )
                       ''')

        # Основная таблица записей
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS service_records
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           fio
                           TEXT
                           NOT
                           NULL,
                           car_brand
                           TEXT
                           NOT
                           NULL,
                           car_model
                           TEXT
                           NOT
                           NULL,
                           service
                           TEXT
                           NOT
                           NULL,
                           date
                           TEXT
                           NOT
                           NULL,
                           time
                           TEXT
                           NOT
                           NULL,
                           timestamp
                           TEXT
                           NOT
                           NULL,
                           phone
                           TEXT,
                           email
                           TEXT,
                           status
                           TEXT
                           DEFAULT
                           'новый'
                           CHECK (
                           status
                           IN
                       (
                           'новый',
                           'в работе',
                           'выполнен',
                           'отменен'
                       )),
                           notes TEXT,
                           master_id INTEGER DEFAULT NULL,
                           master_notes TEXT,
                           admin_notes TEXT,
                           service_duration INTEGER DEFAULT 60,
                           FOREIGN KEY
                       (
                           master_id
                       ) REFERENCES users
                       (
                           id
                       ) ON DELETE SET NULL
                           )
                       ''')

        # Таблица услуг
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS services
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           duration
                           INTEGER
                           DEFAULT
                           60,
                           price
                           REAL
                           DEFAULT
                           0.0,
                           emoji
                           TEXT
                           DEFAULT
                           '🛠️'
                       )
                       ''')

        # Индексы
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON service_records(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_master ON service_records(master_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON service_records(date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_role ON users(role)')

        # Заполняем услуги
        self._populate_default_services(cursor)

    def _populate_default_services(self, cursor):
        """Заполнение таблицы услуг"""
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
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
<<<<<<< HEAD
                           INSERT
                           OR IGNORE INTO services (name, duration, price, emoji)
                VALUES (?, ?, ?, ?)
                           ''', service)

    def _db_worker(self):
        """Рабочий поток для работы с БД"""
        conn = sqlite3.connect(self.db_name, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA busy_timeout = 5000")

        cursor = conn.cursor()

        while True:
            try:
                # Получаем задачу из очереди
                request_id, operation, func, args, kwargs = self.requests.get()

                try:
                    # Выполняем операцию
                    if operation == "init":
                        func(cursor)
                        conn.commit()
                        self.results[request_id] = (True, None)
                    elif operation == "execute":
                        result = func(cursor, *args, **kwargs)
                        conn.commit()
                        self.results[request_id] = (True, result)
                    elif operation == "fetchall":
                        cursor.execute(*args, **kwargs)
                        rows = cursor.fetchall()
                        self.results[request_id] = (True, [dict(row) for row in rows])
                    elif operation == "fetchone":
                        cursor.execute(*args, **kwargs)
                        row = cursor.fetchone()
                        self.results[request_id] = (True, dict(row) if row else None)
                    elif operation == "lastrowid":
                        cursor.execute(*args, **kwargs)
                        conn.commit()
                        self.results[request_id] = (True, cursor.lastrowid)
                    elif operation == "rowcount":
                        cursor.execute(*args, **kwargs)
                        conn.commit()
                        self.results[request_id] = (True, cursor.rowcount > 0)
                except Exception as e:
                    self.results[request_id] = (False, str(e))

            except Exception as e:
                print(f"Ошибка в рабочем потоке БД: {e}")

    def _execute_sync(self, operation, func=None, args=(), kwargs=None):
        """Синхронное выполнение операции с БД"""
        if kwargs is None:
            kwargs = {}

        with self.lock:
            request_id = self.result_id
            self.result_id += 1

            # Помещаем задачу в очередь
            self.requests.put((request_id, operation, func, args, kwargs))

            # Ждем результат
            while request_id not in self.results:
                time.sleep(0.01)

            success, result = self.results.pop(request_id)

            if not success:
                raise Exception(result)

            return result


class CarServiceDB:
    """Основной класс для работы с БД (потокобезопасный)"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, db_name="car_service.db"):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CarServiceDB, cls).__new__(cls)
        return cls._instance

    def __init__(self, db_name="car_service.db"):
        if not hasattr(self, 'initialized'):
            self.db = ThreadSafeDB(db_name)
            self.initialized = True

    def _hash_password(self, password: str) -> str:
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()
=======
                INSERT OR IGNORE INTO services (name, duration, price, emoji)
                VALUES (?, ?, ?, ?)
            ''', service)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя"""
        try:
<<<<<<< HEAD
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT id, username, role, full_name, phone, email, is_available
                      FROM users
                      WHERE username = ?
                        AND password = ?
                      ''', (username, self._hash_password(password))),
                kwargs={}
            )
            return result
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка аутентификации: {e}")
            return None

    def register_user(self, username: str, password: str, role: str,
                      full_name: str, phone: str = "", email: str = "") -> bool:
        """Регистрация нового пользователя"""
        try:
<<<<<<< HEAD
            self.db._execute_sync(
                "lastrowid",
                args=('''
                      INSERT INTO users (username, password, role, full_name, phone, email, created_at, is_available)
                      VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                      ''', (username, self._hash_password(password), role, full_name, phone, email,
                            datetime.now().isoformat())),
                kwargs={}
            )
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Ошибка регистрации: {e}")
            return False

    def get_all_users(self, role: str = None, available_only: bool = False) -> List[Dict]:
        """Получение всех пользователей"""
        try:
            query = '''
                    SELECT id, \
                           username, \
                           role, \
                           full_name, \
                           phone, \
                           email, \
                           created_at, \
                           is_available
                    FROM users \
                    WHERE 1 = 1 \
                    '''
            params = []

            if role:
                query += " AND role = ?"
                params.append(role)

            if available_only:
                query += " AND is_available = 1"

            query += " ORDER BY full_name"

            return self.db._execute_sync("fetchall", args=(query, params), kwargs={})
        except Exception as e:
            print(f"Ошибка получения пользователей: {e}")
            return []

    def update_master_availability(self, master_id: int, is_available: bool) -> bool:
        """Обновление статуса доступности мастера"""
        try:
            return self.db._execute_sync(
                "rowcount",
                args=('''
                      UPDATE users
                      SET is_available = ?
                      WHERE id = ?
                        AND role = 'master'
                      ''', (1 if is_available else 0, master_id)),
                kwargs={}
            )
        except Exception as e:
            print(f"Ошибка обновления доступности мастера: {e}")
            return False

    def is_master_available(self, master_id: int, date: str, time: str, duration: int = 60) -> bool:
        """Проверка доступности мастера"""
        try:
            # Проверяем общую доступность мастера
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT is_available
                      FROM users
                      WHERE id = ?
                        AND role = 'master'
                      ''', (master_id,)),
                kwargs={}
            )

            if not result or result['is_available'] == 0:
                return False

            # Проверяем наличие других заявок в это же время
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT COUNT(*) as count
                      FROM service_records
                      WHERE master_id = ?
                        AND date = ?
                        AND status NOT IN ('отменен'
                          , 'выполнен')
                        AND time = ?
                      ''', (master_id, date, time)),
                kwargs={}
            )

            return result['count'] == 0
        except Exception as e:
            print(f"Ошибка проверки доступности мастера: {e}")
            return False

    def add_record(self, fio: str, car_brand: str, car_model: str, service: str,
                   date: str, time: str, phone: str = "", email: str = "",
                   notes: str = "", master_id: int = None) -> Optional[int]:
        """Добавление новой записи"""
        try:
            # Получаем продолжительность услуги
            result = self.db._execute_sync(
                "fetchone",
                args=('SELECT duration FROM services WHERE name = ?', (service,)),
                kwargs={}
            )
            duration = result['duration'] if result else 60

            # Проверка на конфликт времени
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT COUNT(*) as count
                      FROM service_records
                      WHERE date = ? AND time = ? AND status NOT IN ('отменен', 'выполнен')
                      ''', (date, time)),
                kwargs={}
            )

            if result['count'] > 0:
                return None

            # Если указан мастер, проверяем его доступность
            if master_id:
                if not self.is_master_available(master_id, date, time, duration):
                    return None
                self.update_master_availability(master_id, False)

            record_id = self.db._execute_sync(
                "lastrowid",
                args=('''
                      INSERT INTO service_records
                      (fio, car_brand, car_model, service, date, time, timestamp,
                       phone, email, notes, status, master_id, service_duration)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                      ''', (fio, car_brand, car_model, service, date, time, datetime.now().isoformat(),
                            phone, email, notes, 'новый' if not master_id else 'в работе',
                            master_id, duration)),
                kwargs={}
            )

            return record_id
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка добавления записи: {e}")
            return None

    def get_all_records(self, status: str = None, master_id: int = None) -> List[Dict]:
<<<<<<< HEAD
        """Получение всех записей"""
        try:
            query = '''
                    SELECT r.id, \
                           r.fio, \
                           r.car_brand, \
                           r.car_model, \
                           r.service, \
                           r.date, \
                           r.time, \
                           r.timestamp, \
                           r.phone, \
                           r.email, \
                           r.status, \
                           r.notes, \
                           r.master_id, \
                           r.master_notes, \
                           r.service_duration, \
                           u.full_name    as master_name, \
                           u.is_available as master_available
                    FROM service_records r
                             LEFT JOIN users u ON r.master_id = u.id
                    WHERE 1 = 1 \
                    '''
            params = []

            if status:
                query += " AND r.status = ?"
                params.append(status)

            if master_id is not None:
                query += " AND r.master_id = ?"
                params.append(master_id)

            query += " ORDER BY r.date ASC, r.time ASC"

            return self.db._execute_sync("fetchall", args=(query, params), kwargs={})
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка получения записей: {e}")
            return []

    def get_record_by_id(self, record_id: int) -> Optional[Dict]:
        """Получение записи по ID"""
        try:
<<<<<<< HEAD
            return self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT r.*,
                             u.full_name    as master_name,
                             u.is_available as master_available
                      FROM service_records r
                               LEFT JOIN users u ON r.master_id = u.id
                      WHERE r.id = ?
                      ''', (record_id,)),
                kwargs={}
            )
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка получения записи: {e}")
            return None

    def update_record(self, record_id: int, **kwargs) -> bool:
        """Обновление записи"""
        try:
<<<<<<< HEAD
            if not kwargs:
                return False

            set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
            values = list(kwargs.values())
            values.append(record_id)

            return self.db._execute_sync(
                "rowcount",
                args=(f'''
                    UPDATE service_records 
                    SET {set_clause}
                    WHERE id = ?
                ''', values),
                kwargs={}
            )
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка обновления записи: {e}")
            return False

    def assign_to_master(self, record_id: int, master_id: int) -> bool:
        """Назначение записи мастеру"""
        try:
<<<<<<< HEAD
            # Получаем информацию о записи
            result = self.db._execute_sync(
                "fetchone",
                args=('SELECT date, time, service_duration FROM service_records WHERE id = ?', (record_id,)),
                kwargs={}
            )

            if not result:
                return False

            date, time, duration = result['date'], result['time'], result['service_duration']

            # Проверяем доступность мастера
            if not self.is_master_available(master_id, date, time, duration):
                return False

            success = self.db._execute_sync(
                "rowcount",
                args=('''
                      UPDATE service_records
                      SET master_id = ?,
                          status    = 'в работе'
                      WHERE id = ?
                      ''', (master_id, record_id)),
                kwargs={}
            )

            if success:
                self.update_master_availability(master_id, False)

            return success
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка назначения мастеру: {e}")
            return False

    def complete_record(self, record_id: int, master_notes: str = "") -> bool:
<<<<<<< HEAD
        """Завершение записи"""
        try:
            # Получаем ID мастера
            result = self.db._execute_sync(
                "fetchone",
                args=('SELECT master_id FROM service_records WHERE id = ?', (record_id,)),
                kwargs={}
            )
            master_id = result['master_id'] if result else None

            success = self.db._execute_sync(
                "rowcount",
                args=('''
                      UPDATE service_records
                      SET status       = 'выполнен',
                          master_notes = ?
                      WHERE id = ?
                      ''', (master_notes, record_id)),
                kwargs={}
            )

            # Освобождаем мастера
            if success and master_id:
                self.update_master_availability(master_id, True)

            return success
        except Exception as e:
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            print(f"Ошибка завершения записи: {e}")
            return False

    def delete_record(self, record_id: int) -> bool:
<<<<<<< HEAD
        """Удаление записи"""
        try:
            # Получаем ID мастера перед удалением
            result = self.db._execute_sync(
                "fetchone",
                args=('SELECT master_id FROM service_records WHERE id = ?', (record_id,)),
                kwargs={}
            )
            master_id = result['master_id'] if result else None

            success = self.db._execute_sync(
                "rowcount",
                args=('''
                      UPDATE service_records
                      SET status = 'отменен'
                      WHERE id = ?
                      ''', (record_id,)),
                kwargs={}
            )

            # Освобождаем мастера
            if success and master_id:
                self.update_master_availability(master_id, True)

            return success
        except Exception as e:
            print(f"Ошибка удаления записи: {e}")
            return False

    def delete_master(self, master_id: int) -> bool:
        """Удаление мастера"""
        try:
            # Сначала освобождаем все записи мастера
            self.db._execute_sync(
                "execute",
                args=('''
                      UPDATE service_records
                      SET master_id = NULL,
                          status    = 'новый'
                      WHERE master_id = ?
                        AND status = 'в работе'
                      ''', (master_id,)),
                kwargs={}
            )

            # Затем удаляем мастера
            return self.db._execute_sync(
                "rowcount",
                args=('''
                      DELETE
                      FROM users
                      WHERE id = ?
                        AND role = 'master'
                      ''', (master_id,)),
                kwargs={}
            )
        except Exception as e:
            print(f"Ошибка удаления мастера: {e}")
            return False

    def get_available_times(self, date: str) -> List[str]:
        """Получение доступного времени"""
        try:
            result = self.db._execute_sync(
                "fetchall",
                args=('''
                      SELECT time
                      FROM service_records
                      WHERE date = ? AND status NOT IN ('отменен', 'выполнен')
                      ORDER BY time
                      ''', (date,)),
                kwargs={}
            )

            busy_times = [row['time'] for row in result]

            available = []
            for hour in range(9, 18):
                time_str = f"{hour:02d}:00"
                if time_str not in busy_times:
                    available.append(time_str)

            return available
        except Exception:
            return []

    def get_statistics(self) -> Dict:
        """Получение статистики"""
        try:
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT COUNT(*)                                             as total,
                             SUM(CASE WHEN status = 'выполнен' THEN 1 ELSE 0 END) as completed,
                             SUM(CASE WHEN status = 'отменен' THEN 1 ELSE 0 END)  as cancelled,
                             COUNT(DISTINCT car_brand)                            as unique_brands
                      FROM service_records
                      ''', ()),
                kwargs={}
            )

            stats = result if result else {
                "total": 0,
                "completed": 0,
                "cancelled": 0,
                "unique_brands": 0
            }

            # Добавляем статистику по мастерам
            masters_result = self.db._execute_sync(
                "fetchone",
                args=('SELECT COUNT(*) as count FROM users WHERE role = "master"', ()),
                kwargs={}
            )
            stats['total_masters'] = masters_result['count'] if masters_result else 0

            available_result = self.db._execute_sync(
                "fetchone",
                args=('SELECT COUNT(*) as count FROM users WHERE role = "master" AND is_available = 1', ()),
                kwargs={}
            )
            stats['available_masters'] = available_result['count'] if available_result else 0

            return stats
        except Exception:
            return {
                "total": 0,
                "completed": 0,
                "cancelled": 0,
                "unique_brands": 0,
                "total_masters": 0,
                "available_masters": 0
            }
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

    def get_services(self) -> List[Dict]:
        """Получение списка услуг"""
        try:
<<<<<<< HEAD
            return self.db._execute_sync(
                "fetchall",
                args=('SELECT * FROM services ORDER BY name', ()),
                kwargs={}
            )
        except Exception:
            return []

    def get_master_schedule(self, master_id: int, date: str = None) -> List[Dict]:
        """Получение расписания мастера"""
        try:
            query = '''
                    SELECT id, date, time, fio, car_brand, car_model, service, status, service_duration
                    FROM service_records
                    WHERE master_id = ? AND status NOT IN ('отменен', 'выполнен') \
                    '''
            params = [master_id]

            if date:
                query += " AND date = ?"
                params.append(date)

            query += " ORDER BY date, time"

            return self.db._execute_sync("fetchall", args=(query, params), kwargs={})
        except Exception as e:
            print(f"Ошибка получения расписания: {e}")
            return []

    def search_records(self, search_term: str) -> List[Dict]:
        """Поиск записей"""
        try:
            search_pattern = f'%{search_term}%'
            return self.db._execute_sync(
                "fetchall",
                args=('''
                      SELECT r.id,
                             r.fio,
                             r.car_brand,
                             r.car_model,
                             r.service,
                             r.date,
                             r.time,
                             r.phone,
                             r.status,
                             r.service_duration,
                             u.full_name    as master_name,
                             u.is_available as master_available
                      FROM service_records r
                               LEFT JOIN users u ON r.master_id = u.id
                      WHERE (r.fio LIKE ? OR r.car_brand LIKE ? OR
                             r.car_model LIKE ? OR r.phone LIKE ?)
                      ORDER BY r.date ASC, r.time ASC
                      ''', (search_pattern, search_pattern, search_pattern, search_pattern)),
                kwargs={}
            )
        except Exception as e:
            print(f"Ошибка поиска: {e}")
            return []

    def get_today_records_count(self) -> int:
        """Количество записей на сегодня"""
        try:
            today = datetime.now().strftime("%d.%m.%Y")
            result = self.db._execute_sync(
                "fetchone",
                args=('''
                      SELECT COUNT(*) as count
                      FROM service_records
                      WHERE date = ? AND status NOT IN ('отменен', 'выполнен')
                      ''', (today,)),
                kwargs={}
            )
            return result['count'] if result else 0
        except Exception:
            return 0
=======
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM services ORDER BY name')
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error:
            return []
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
