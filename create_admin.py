#!/usr/bin/env python3
"""
Скрипт для создания администратора
Запустите этот скрипт, чтобы создать учетную запись администратора
"""

from database import CarServiceDB
import hashlib
from datetime import datetime


def create_admin():
    db = CarServiceDB()

    print("=" * 50)
    print("Создание учетной записи администратора")
    print("=" * 50)

    username = input("Введите логин администратора: ").strip()
    password = input("Введите пароль администратора: ").strip()
    full_name = input("Введите ФИО администратора: ").strip()
    phone = input("Введите телефон администратора (необязательно): ").strip()
    email = input("Введите email администратора (необязательно): ").strip()

    if not username or not password or not full_name:
        print("Ошибка: Логин, пароль и ФИО обязательны для заполнения!")
        return

    # Хешируем пароль
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    created_at = datetime.now().isoformat()

    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (username, password, role, full_name, phone, email, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, 'admin', full_name, phone, email, created_at))

            conn.commit()
            print("=" * 50)
            print("✅ Администратор успешно создан!")
            print(f"Логин: {username}")
            print(f"ФИО: {full_name}")
            print("=" * 50)
            print("\nТеперь вы можете войти в систему с этими учетными данными.")

    except Exception as e:
        print(f"Ошибка при создании администратора: {e}")


if __name__ == "__main__":
    create_admin()