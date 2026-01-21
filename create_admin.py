#!/usr/bin/env python3
<<<<<<< HEAD
import sqlite3
=======
"""
Скрипт для создания администратора
Запустите этот скрипт, чтобы создать учетную запись администратора
"""

>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
from database import CarServiceDB
import hashlib
from datetime import datetime


def create_admin():
    db = CarServiceDB()

    print("=" * 50)
    print("Создание учетной записи администратора")
    print("=" * 50)

<<<<<<< HEAD
    while True:
        username = input("Введите логин администратора: ").strip()

        # Проверяем, существует ли пользователь с таким логином
        try:
            users = db.get_all_users()
            existing = any(user['username'] == username for user in users)

            if existing:
                print(f"⚠️  Пользователь с логином '{username}' уже существует!")
                choice = input("Хотите создать другого администратора? (да/нет): ").strip().lower()
                if choice == 'да':
                    continue
                else:
                    print("Создание администратора отменено.")
                    return
        except Exception as e:
            print(f"Ошибка при проверке пользователя: {e}")
            continue

        password = input("Введите пароль администратора: ").strip()
        confirm_password = input("Подтвердите пароль: ").strip()

        if password != confirm_password:
            print("❌ Пароли не совпадают! Попробуйте снова.")
            continue

        full_name = input("Введите ФИО администратора: ").strip()
        phone = input("Введите телефон администратора (необязательно): ").strip()
        email = input("Введите email администратора (необязательно): ").strip()

        if not username or not password or not full_name:
            print("❌ Ошибка: Логин, пароль и ФИО обязательны для заполнения!")
            continue

        try:
            if db.register_user(username, password, 'admin', full_name, phone, email):
                print("=" * 50)
                print("✅ Администратор успешно создан!")
                print(f"Логин: {username}")
                print(f"ФИО: {full_name}")
                print("=" * 50)
                print("\nТеперь вы можете войти в систему с этими учетными данными.")
                break
            else:
                print("❌ Ошибка: Пользователь с таким логином уже существует. Попробуйте другой логин.")
                continue

        except Exception as e:
            print(f"❌ Ошибка при создании администратора: {e}")
            break


def list_admins():
    """Показать список существующих администраторов"""
    db = CarServiceDB()

    try:
        admins = db.get_all_users(role='admin')

        if admins:
            print("\n" + "=" * 50)
            print("Существующие администраторы:")
            print("=" * 50)
            for admin in admins:
                print(
                    f"Логин: {admin['username']}, ФИО: {admin['full_name']}, Дата создания: {admin['created_at'][:10]}")
            print("=" * 50)
        else:
            print("\n⚠️  В системе нет администраторов!")
    except Exception as e:
        print(f"Ошибка при получении списка администраторов: {e}")


if __name__ == "__main__":
    list_admins()
    print("\n")

    while True:
        create_admin()

        choice = input("\nХотите создать еще одного администратора? (да/нет): ").strip().lower()
        if choice != 'да':
            break
=======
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
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
