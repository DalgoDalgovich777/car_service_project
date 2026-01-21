import tkinter as tk
<<<<<<< HEAD
from tkinter import ttk, messagebox, font
from datetime import datetime
=======
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
from database import CarServiceDB
from admin import AdminPanel
from masters import MasterPanel
from tkcalendar import DateEntry
<<<<<<< HEAD
import threading
=======
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327


class AuthWindow:
    def __init__(self, root):
        self.root = root
<<<<<<< HEAD
        self.root.title("🚗 Автомастерская - Вход")
        self.root.geometry("450x500")

        # Настраиваем стиль
        self.setup_styles()
=======
        self.root.title("🚗 Автомастерская 'ВИТЯЗЬ' - Вход")
        self.root.geometry("500x600")
        self.root.configure(bg='#1a1a2e')
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Центрирование окна
        self.center_window()

        # Инициализация базы данных
        self.db = CarServiceDB()

<<<<<<< HEAD
        self.setup_ui()

    def setup_styles(self):
        """Настройка стилей приложения"""
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Цветовая схема
        self.colors = {
            'primary': '#2563eb',
            'secondary': '#3b82f6',
            'accent': '#60a5fa',
            'light': '#f8fafc',
            'dark': '#1e293b',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'card': '#ffffff',
            'border': '#e2e8f0'
        }

        # Настраиваем стили
        self.style.configure('Title.TLabel',
                             font=('Segoe UI', 18, 'bold'),
                             foreground=self.colors['dark'])

        self.style.configure('Card.TFrame',
                             background=self.colors['card'],
                             relief='solid',
                             borderwidth=1)

        self.style.configure('Accent.TButton',
                             font=('Segoe UI', 10, 'bold'),
                             background=self.colors['primary'],
                             foreground='white',
                             borderwidth=0,
                             padding=10)

        self.style.map('Accent.TButton',
                       background=[('active', self.colors['secondary'])])

        self.style.configure('Input.TEntry',
                             fieldbackground=self.colors['light'],
                             borderwidth=1,
                             relief='solid')

        self.root.configure(bg=self.colors['light'])
=======
        # Переменные
        self.colors = {
            'primary': '#0f4c75',
            'secondary': '#3282b8',
            'accent': '#bbe1fa',
            'dark_bg': '#1a1a2e',
            'card_bg': '#16213e',
            'text_light': '#FFFFFF',
            'text_muted': '#BBBBBB'
        }

        self.setup_ui()
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
<<<<<<< HEAD
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
=======
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """Настройка интерфейса авторизации"""
        # Основной контейнер
<<<<<<< HEAD
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill='both', expand=True)

        # Заголовок
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill='x', pady=(0, 30))

        ttk.Label(title_frame,
                  text="🚗 АВТОМАСТЕРСКАЯ",
                  style='Title.TLabel').pack()

        ttk.Label(title_frame,
                  text="Система управления записями",
                  font=('Segoe UI', 12),
                  foreground=self.colors['dark']).pack(pady=(5, 0))

        # Карточка входа
        card = ttk.Frame(main_frame, style='Card.TFrame', padding=20)
        card.pack(fill='both', expand=True)

        ttk.Label(card,
                  text="Вход в систему",
                  font=('Segoe UI', 14, 'bold'),
                  foreground=self.colors['dark']).pack(pady=(0, 20))

        # Поля ввода
        fields = [
            ("Логин:", "username"),
            ("Пароль:", "password", True)
        ]

        self.entries = {}

        for label, field, *options in fields:
            frame = ttk.Frame(card)
            frame.pack(fill='x', pady=8)

            ttk.Label(frame,
                      text=label,
                      font=('Segoe UI', 10),
                      width=10).pack(side='left')

            if options and options[0]:  # Пароль
                entry = ttk.Entry(frame,
                                  font=('Segoe UI', 11),
                                  show="*",
                                  style='Input.TEntry')
            else:
                entry = ttk.Entry(frame,
                                  font=('Segoe UI', 11),
                                  style='Input.TEntry')

            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            self.entries[field] = entry

        # Кнопка входа
        ttk.Button(card,
                   text="ВОЙТИ",
                   style='Accent.TButton',
                   command=self.login).pack(fill='x', pady=(20, 10))

        # Ссылка на регистрацию
        ttk.Button(card,
                   text="Регистрация нового мастера",
                   command=self.show_register,
                   style='TButton').pack(fill='x')

    def show_register(self):
        """Показать окно регистрации"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Регистрация мастера")
        dialog.geometry("400x450")
        dialog.configure(bg=self.colors['light'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрирование
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

        # Заголовок
        ttk.Label(dialog,
                  text="Регистрация мастера",
                  font=('Segoe UI', 14, 'bold'),
                  background=self.colors['light']).pack(pady=20)

        # Поля регистрации
        fields = [
            ("Логин:", "username"),
            ("Пароль:", "password", True),
            ("ФИО:", "full_name"),
            ("Телефон:", "phone"),
            ("Email:", "email")
        ]

        reg_entries = {}

        for label, field, *options in fields:
            frame = ttk.Frame(dialog, padding=5)
            frame.pack(fill='x', padx=20)
            frame.configure(background=self.colors['light'])

            ttk.Label(frame,
                      text=label,
                      font=('Segoe UI', 10),
                      background=self.colors['light'],
                      width=12).pack(side='left')

            if options and options[0]:  # Пароль
                entry = ttk.Entry(frame,
                                  font=('Segoe UI', 11),
                                  show="*")
            else:
                entry = ttk.Entry(frame,
                                  font=('Segoe UI', 11))

            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            reg_entries[field] = entry

        def register():
            """Обработка регистрации"""
            data = {field: reg_entries[field].get().strip() for field in reg_entries}

            if not all(data.values()):
                messagebox.showerror("Ошибка", "Все поля обязательны для заполнения")
                return

            if self.db.register_user(data['username'], data['password'], 'master',
                                     data['full_name'], data['phone'], data['email']):
                messagebox.showinfo("Успех", "Регистрация успешна!")
                dialog.destroy()
            else:
                messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует")

        ttk.Button(dialog,
                   text="ЗАРЕГИСТРИРОВАТЬСЯ",
                   style='Accent.TButton',
                   command=register).pack(pady=20)

    def login(self):
        """Обработка входа"""
        username = self.entries['username'].get().strip()
        password = self.entries['password'].get().strip()
=======
        main_frame = ttk.Frame(self.root, style='Dark.TFrame')
        main_frame.pack(fill='both', expand=True, padx=30, pady=30)

        # Заголовок
        title_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        title_frame.pack(fill='x', pady=(0, 30))

        ttk.Label(title_frame,
                  text="🚗 АВТОМАСТЕРСКАЯ 'ВИТЯЗЬ'",
                  font=('Segoe UI', 22, 'bold'),
                  foreground=self.colors['accent'],
                  background=self.colors['dark_bg']).pack()

        ttk.Label(title_frame,
                  text="Премиум обслуживание автомобилей",
                  font=('Segoe UI', 12),
                  foreground=self.colors['text_muted'],
                  background=self.colors['dark_bg']).pack(pady=(5, 0))

        # Вкладки (Вход/Регистрация)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)

        # Вкладка входа
        self.setup_login_tab()

        # Вкладка регистрации
        self.setup_register_tab()

    def setup_login_tab(self):
        """Вкладка входа"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Вход")

        # Поля входа
        fields_frame = ttk.Frame(frame, style='Card.TFrame')
        fields_frame.pack(fill='both', expand=True, padx=20, pady=20)

        ttk.Label(fields_frame, text="Вход в систему",
                  font=('Segoe UI', 16, 'bold')).pack(pady=(0, 30))

        # Логин
        ttk.Label(fields_frame, text="Логин:").pack(anchor='w', pady=(10, 0))
        self.login_username = ttk.Entry(fields_frame, font=('Segoe UI', 11))
        self.login_username.pack(fill='x', pady=(5, 15))
        # УБРАНО АВТОЗАПОЛНЕНИЕ: self.login_username.insert(0, "admin")

        # Пароль
        ttk.Label(fields_frame, text="Пароль:").pack(anchor='w')
        self.login_password = ttk.Entry(fields_frame, font=('Segoe UI', 11), show="*")
        self.login_password.pack(fill='x', pady=(5, 15))
        # УБРАНО АВТОЗАПОЛНЕНИЕ: self.login_password.insert(0, "admin123")

        # Кнопка входа
        ttk.Button(fields_frame, text="Войти",
                   command=self.login,
                   style='Accent.TButton').pack(fill='x', pady=20)

    def setup_register_tab(self):
        """Вкладка регистрации"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Регистрация")

        # Поля регистрации
        fields_frame = ttk.Frame(frame, style='Card.TFrame')
        fields_frame.pack(fill='both', expand=True, padx=20, pady=20)

        ttk.Label(fields_frame, text="Регистрация мастера",
                  font=('Segoe UI', 16, 'bold')).pack(pady=(0, 20))

        # Поля для регистрации
        fields = [
            ("Логин:", "reg_username"),
            ("Пароль:", "reg_password", True),
            ("ФИО:", "reg_fullname"),
            ("Телефон:", "reg_phone"),
            ("Email:", "reg_email")
        ]

        self.reg_entries = {}

        for label, field, *options in fields:
            ttk.Label(fields_frame, text=label).pack(anchor='w', pady=(10, 0))

            if options and options[0]:  # Пароль
                entry = ttk.Entry(fields_frame, font=('Segoe UI', 11), show="*")
            else:
                entry = ttk.Entry(fields_frame, font=('Segoe UI', 11))

            entry.pack(fill='x', pady=(5, 15))
            self.reg_entries[field] = entry

        # Кнопка регистрации
        ttk.Button(fields_frame, text="Зарегистрироваться",
                   command=self.register,
                   style='Accent.TButton').pack(fill='x', pady=20)

    def login(self):
        """Обработка входа"""
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return

        user = self.db.authenticate_user(username, password)

        if user:
<<<<<<< HEAD
            self.root.destroy()
=======
            self.root.destroy()  # Закрываем окно авторизации
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            self.open_main_app(user)
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

<<<<<<< HEAD
=======
    def register(self):
        """Обработка регистрации"""
        # Собираем данные
        data = {
            'username': self.reg_entries['reg_username'].get().strip(),
            'password': self.reg_entries['reg_password'].get().strip(),
            'full_name': self.reg_entries['reg_fullname'].get().strip(),
            'phone': self.reg_entries['reg_phone'].get().strip(),
            'email': self.reg_entries['reg_email'].get().strip()
        }

        # Проверяем заполнение
        if not all(data.values()):
            messagebox.showerror("Ошибка", "Все поля обязательны для заполнения")
            return

        # Регистрируем пользователя (только как мастера)
        if self.db.register_user(data['username'], data['password'], 'master',
                                 data['full_name'], data['phone'], data['email']):
            messagebox.showinfo("Успех", "Регистрация успешна! Теперь вы можете войти в систему.")
            self.notebook.select(0)  # Переключаемся на вкладку входа
            self.clear_registration_form()
        else:
            messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует")

    def clear_registration_form(self):
        """Очистка формы регистрации"""
        for entry in self.reg_entries.values():
            entry.delete(0, tk.END)

>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
    def open_main_app(self, user):
        """Открытие главного приложения"""
        root = tk.Tk()
        app = CarServiceApp(root, self.db, user)
        app.run()


class CarServiceApp:
    def __init__(self, root, db, current_user):
        self.root = root
        self.db = db
        self.current_user = current_user

        # Настройка окна в зависимости от роли
        if current_user['role'] == 'admin':
<<<<<<< HEAD
            self.root.title(f"Автомастерская - Администратор")
            self.root.geometry("1100x650")
            self.admin_panel = AdminPanel(root, db, current_user)
        else:
            self.root.title(f"Автомастерская - Мастер")
            self.root.geometry("900x600")
            self.master_panel = MasterPanel(root, db, current_user)

        # Центрирование окна
        self.center_window()
=======
            self.root.title(f"🚗 Автомастерская 'ВИТЯЗЬ' - Администратор: {current_user['full_name']}")
            self.root.geometry("1200x700")
            self.admin_panel = AdminPanel(root, db, current_user)
        else:
            self.root.title(f"🚗 Автомастерская 'ВИТЯЗЬ' - Мастер: {current_user['full_name']}")
            self.root.geometry("1000x600")
            self.master_panel = MasterPanel(root, db, current_user)

        self.root.configure(bg='#1a1a2e')
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Меню
        self.setup_menu()

<<<<<<< HEAD
=======
        # Центрирование окна
        self.center_window()

>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
<<<<<<< HEAD
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
=======
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def setup_menu(self):
        """Настройка меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
<<<<<<< HEAD
        file_menu.add_command(label="Обновить", command=self.refresh_data)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.on_closing)
=======

        # УБРАН ЭКСПОРТ: file_menu.add_command(label="Экспорт в CSV", command=self.export_data)
        # УБРАН РАЗДЕЛИТЕЛЬ: file_menu.add_separator()

        file_menu.add_command(label="Выход", command=self.root.quit)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Меню справка
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Справка", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)

<<<<<<< HEAD
    def refresh_data(self):
        """Обновление данных"""
        if self.current_user['role'] == 'admin':
            if hasattr(self.admin_panel, 'refresh_requests'):
                self.admin_panel.refresh_requests()
            if hasattr(self.admin_panel, 'refresh_masters'):
                self.admin_panel.refresh_masters()
        else:
            if hasattr(self.master_panel, 'refresh_current_jobs'):
                self.master_panel.refresh_current_jobs()
                self.master_panel.refresh_completed_jobs()

    def show_about(self):
        """Показать информацию о программе"""
        about_text = f"""
        Автомастерская - Система управления

        Версия: 3.0
        Пользователь: {self.current_user['full_name']}
        Роль: {'Администратор' if self.current_user['role'] == 'admin' else 'Мастер'}

        Система управления записями клиентов
        с учетом занятости мастеров.
        (Потокобезопасная версия)
=======
    def show_about(self):
        """Показать информацию о программе"""
        about_text = f"""
        Автомастерская 'ВИТЯЗЬ' - Система управления

        Версия: 2.0
        Пользователь: {self.current_user['full_name']}
        Роль: {'Администратор' if self.current_user['role'] == 'admin' else 'Мастер'}

        Разработчик: Команда ВИТЯЗЬ
        Контакты: info@vityaz-auto.ru
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        © 2024 Все права защищены
        """

        messagebox.showinfo("О программе", about_text)

<<<<<<< HEAD
    def on_closing(self):
        """Обработка закрытия приложения"""
        self.root.quit()

    def run(self):
        """Запуск приложения"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
=======
    def run(self):
        """Запуск приложения"""
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        self.root.mainloop()


if __name__ == "__main__":
    # Проверяем наличие tkcalendar
    try:
        from tkcalendar import DateEntry
    except ImportError:
        print("Установите tkcalendar: pip install tkcalendar")
        exit(1)

<<<<<<< HEAD
    root = tk.Tk()
=======
    # Настраиваем стили
    import tkinter.ttk as ttk

    root = tk.Tk()

    # Создаем стили
    style = ttk.Style()
    style.theme_use('clam')

    # Настраиваем стиль для темной темы
    colors = {
        'primary': '#0f4c75',
        'secondary': '#3282b8',
        'accent': '#bbe1fa',
        'dark_bg': '#1a1a2e',
        'card_bg': '#16213e',
        'light_bg': '#0f3460',
        'success': '#4CAF50',
        'warning': '#FF9800',
        'error': '#F44336',
        'text_light': '#FFFFFF',
        'text_muted': '#BBBBBB'
    }

    style.configure('Dark.TFrame', background=colors['dark_bg'])
    style.configure('Card.TFrame', background=colors['card_bg'], relief='raised', borderwidth=1)
    style.configure('Accent.TButton', background=colors['secondary'],
                    foreground=colors['text_light'], font=('Segoe UI', 10, 'bold'))
    style.map('Accent.TButton', background=[('active', colors['primary'])])

    # Запускаем окно авторизации
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
    auth_app = AuthWindow(root)
    root.mainloop()