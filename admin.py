import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from database import CarServiceDB
from tkcalendar import DateEntry
import time


class AdminPanel:
    def __init__(self, parent, db, current_user):
        self.parent = parent
        self.db = db
        self.current_user = current_user

        # Настройка стилей
        self.setup_styles()

        self.setup_ui()

    def setup_styles(self):
        """Настройка стилей"""
        self.style = ttk.Style()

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

        # Настраиваем стили для Treeview
        self.style.configure('Treeview',
                             background=self.colors['card'],
                             foreground=self.colors['dark'],
                             rowheight=25,
                             fieldbackground=self.colors['card'])

        self.style.map('Treeview',
                       background=[('selected', self.colors['accent'])])

        self.style.configure('Treeview.Heading',
                             background=self.colors['light'],
                             foreground=self.colors['dark'],
                             relief='flat',
                             font=('Segoe UI', 10, 'bold'))

        # Стили для вкладок
        self.style.configure('TNotebook',
                             background=self.colors['light'],
                             borderwidth=0)

        self.style.configure('TNotebook.Tab',
                             background=self.colors['light'],
                             foreground=self.colors['dark'],
                             padding=[10, 5],
                             font=('Segoe UI', 10))

        self.style.map('TNotebook.Tab',
                       background=[('selected', self.colors['primary'])],
                       foreground=[('selected', 'white')])

    def setup_ui(self):
        """Настройка интерфейса администратора"""
        # Контейнер с отступами
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.pack(fill='both', expand=True)

        # Заголовок
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 15))

        ttk.Label(header_frame,
                  text=f"👑 Администратор: {self.current_user['full_name']}",
                  font=('Segoe UI', 14, 'bold')).pack(side='left')

        # Вкладки
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)

        # Создаем вкладки
        self.setup_dashboard_tab()
        self.setup_requests_tab()
        self.setup_masters_tab()
        self.setup_schedule_tab()

    def setup_dashboard_tab(self):
        """Вкладка главной панели"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📊 Панель управления")

        # Получаем статистику
        stats = self.db.get_statistics()

        # Карточки статистики
        cards_frame = ttk.Frame(frame)
        cards_frame.pack(fill='x', pady=10)

        stats_data = [
            ("Всего заявок", stats['total'], "📋", self.colors['primary']),
            ("Выполнено", stats['completed'], "✅", self.colors['success']),
            ("Отменено", stats['cancelled'], "❌", self.colors['error']),
            ("Всего мастеров", stats['total_masters'], "👨‍🔧", self.colors['warning']),
            ("Свободно мастеров", stats['available_masters'], "🟢", self.colors['success']),
            ("Уникальные марки", stats['unique_brands'], "🚗", self.colors['accent'])
        ]

        for i, (title, value, icon, color) in enumerate(stats_data):
            card = self.create_stat_card(cards_frame, title, value, icon, color)
            card.grid(row=i // 3, column=i % 3, padx=5, pady=5, sticky='nsew')

        for i in range(3):
            cards_frame.columnconfigure(i, weight=1)

        # Быстрые действия
        actions_frame = ttk.LabelFrame(frame, text="Быстрые действия", padding=10)
        actions_frame.pack(fill='x', pady=10)

        actions = [
            ("📝 Создать заявку", self.show_add_request),
            ("👨‍🔧 Управление мастерами", lambda: self.notebook.select(2)),
            ("📅 Расписание", lambda: self.notebook.select(3))
        ]

        for text, command in actions:
            ttk.Button(actions_frame,
                       text=text,
                       command=command).pack(side='left', padx=5)

    def create_stat_card(self, parent, title, value, icon, color):
        """Создание карточки статистики"""
        card = ttk.Frame(parent, relief='solid', borderwidth=1, padding=15)

        ttk.Label(card,
                  text=icon,
                  font=('Segoe UI', 24)).pack()

        ttk.Label(card,
                  text=str(value),
                  font=('Segoe UI', 20, 'bold')).pack(pady=(5, 0))

        ttk.Label(card,
                  text=title,
                  font=('Segoe UI', 9),
                  foreground='#666').pack()

        return card

    def setup_requests_tab(self):
        """Вкладка управления заявками"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📋 Заявки")

        # Панель фильтров и поиска
        filter_frame = ttk.Frame(frame)
        filter_frame.pack(fill='x', pady=(0, 10))

        ttk.Label(filter_frame, text="Статус:").pack(side='left', padx=(0, 5))

        self.status_var = tk.StringVar(value="новый")
        statuses = [("Новые", "новый"), ("В работе", "в работе"),
                    ("Все", "все"), ("Выполнены", "выполнен")]

        for text, value in statuses:
            ttk.Radiobutton(filter_frame,
                            text=text,
                            variable=self.status_var,
                            value=value,
                            command=self.refresh_requests).pack(side='left', padx=2)

        # Поиск
        search_frame = ttk.Frame(filter_frame)
        search_frame.pack(side='right', fill='x', expand=True)

        ttk.Label(search_frame, text="Поиск:").pack(side='left')
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side='left', padx=5)
        search_entry.bind('<Return>', lambda e: self.search_requests())

        ttk.Button(search_frame,
                   text="🔍",
                   width=3,
                   command=self.search_requests).pack(side='left')

        # Таблица заявок
        columns = ('id', 'date', 'time', 'client', 'phone', 'car', 'service', 'status', 'master')
        self.requests_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        # Настраиваем колонки
        headers = [
            ('ID', 50), ('Дата', 90), ('Время', 70),
            ('Клиент', 120), ('Телефон', 100), ('Авто', 120),
            ('Услуга', 120), ('Статус', 90), ('Мастер', 120)
        ]

        for (text, width), col in zip(headers, columns):
            self.requests_tree.heading(col, text=text, anchor='w')
            self.requests_tree.column(col, width=width, anchor='w')

        # Скроллбар
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.requests_tree.yview)
        self.requests_tree.configure(yscrollcommand=scrollbar.set)

        self.requests_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Панель действий
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill='x', pady=5)

        ttk.Button(action_frame,
                   text="➕ Создать заявку",
                   command=self.show_add_request).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="👨‍🔧 Назначить",
                   command=self.assign_selected).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="✅ Завершить",
                   command=self.complete_selected).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="❌ Отменить",
                   command=self.cancel_selected).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="🔄 Обновить",
                   command=self.refresh_requests).pack(side='left', padx=2)

        # Обновляем список
        self.refresh_requests()

    def refresh_requests(self):
        """Обновление списка заявок"""
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        status = self.status_var.get()
        records = self.db.get_all_records(status=None if status == 'все' else status)

        for req in records:
            car_info = f"{req['car_brand']} {req['car_model']}"
            master_name = req.get('master_name', 'Не назначен')

            # Цвет статуса
            status_icon = {
                'новый': '🆕',
                'в работе': '🔧',
                'выполнен': '✅',
                'отменен': '❌'
            }.get(req['status'], '')

            self.requests_tree.insert('', 'end', values=(
                req['id'], req['date'], req['time'], req['fio'],
                req['phone'], car_info, req['service'],
                f"{status_icon} {req['status']}", master_name
            ))

    def search_requests(self):
        """Поиск заявок"""
        search_term = self.search_var.get().strip()
        if not search_term:
            self.refresh_requests()
            return

        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        records = self.db.search_records(search_term)

        for req in records:
            car_info = f"{req['car_brand']} {req['car_model']}"
            master_name = req.get('master_name', 'Не назначен')

            status_icon = {
                'новый': '🆕',
                'в работе': '🔧',
                'выполнен': '✅',
                'отменен': '❌'
            }.get(req['status'], '')

            self.requests_tree.insert('', 'end', values=(
                req['id'], req['date'], req['time'], req['fio'],
                req['phone'], car_info, req['service'],
                f"{status_icon} {req['status']}", master_name
            ))

    def setup_masters_tab(self):
        """Вкладка управления мастерами"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="👨‍🔧 Мастера")

        # Таблица мастеров
        columns = ('id', 'name', 'phone', 'email', 'status', 'workload')
        self.masters_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        headers = [
            ('ID', 50), ('ФИО', 150), ('Телефон', 120),
            ('Email', 150), ('Статус', 100), ('Нагрузка', 80)
        ]

        for (text, width), col in zip(headers, columns):
            self.masters_tree.heading(col, text=text, anchor='w')
            self.masters_tree.column(col, width=width, anchor='w')

        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.masters_tree.yview)
        self.masters_tree.configure(yscrollcommand=scrollbar.set)

        self.masters_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Панель действий
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill='x', pady=5)

        ttk.Button(action_frame,
                   text="➕ Добавить мастера",
                   command=self.show_add_master).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="🗑️ Удалить мастера",
                   command=self.delete_master).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="🔄 Обновить",
                   command=self.refresh_masters).pack(side='left', padx=2)

        # Обновляем список
        self.refresh_masters()

    def refresh_masters(self):
        """Обновление списка мастеров"""
        for item in self.masters_tree.get_children():
            self.masters_tree.delete(item)

        masters = self.db.get_all_users(role='master')

        for master in masters:
            # Получаем количество активных заявок
            active_jobs = len(self.db.get_all_records(status='в работе', master_id=master['id']))

            # Определяем статус с задержкой для избежания блокировок
            status = None
            for attempt in range(3):
                try:
                    status = "🟢 Свободен" if master['is_available'] else "🔴 Занят"
                    break
                except KeyError:
                    # Если ключа нет, пытаемся получить пользователя снова
                    time.sleep(0.1)
                    masters_refreshed = self.db.get_all_users(role='master')
                    for m in masters_refreshed:
                        if m['id'] == master['id']:
                            master = m
                            break

            if status is None:
                status = "❓ Неизвестно"

            self.masters_tree.insert('', 'end', values=(
                master['id'], master['full_name'], master['phone'],
                master['email'], status, active_jobs
            ))

    def setup_schedule_tab(self):
        """Вкладка расписания"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📅 Расписание")

        # Выбор даты
        date_frame = ttk.Frame(frame)
        date_frame.pack(fill='x', pady=(0, 10))

        ttk.Label(date_frame, text="Дата:").pack(side='left')
        self.schedule_date_var = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        self.date_entry = DateEntry(date_frame,
                                    textvariable=self.schedule_date_var,
                                    date_pattern='dd.mm.yyyy',
                                    width=12)
        self.date_entry.pack(side='left', padx=5)

        ttk.Button(date_frame,
                   text="Показать",
                   command=self.refresh_schedule).pack(side='left')

        # Таблица расписания
        columns = ('time', 'client', 'car', 'service', 'master', 'status')
        self.schedule_tree = ttk.Treeview(frame, columns=columns, show='headings', height=20)

        headers = [
            ('Время', 80), ('Клиент', 120), ('Авто', 120),
            ('Услуга', 150), ('Мастер', 120), ('Статус', 100)
        ]

        for (text, width), col in zip(headers, columns):
            self.schedule_tree.heading(col, text=text, anchor='w')
            self.schedule_tree.column(col, width=width, anchor='w')

        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscrollcommand=scrollbar.set)

        self.schedule_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Обновляем расписание
        self.refresh_schedule()

    def refresh_schedule(self):
        """Обновление расписания"""
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)

        date = self.schedule_date_var.get()

        # Получаем все записи на выбранную дату
        all_records = self.db.get_all_records()
        today_records = [r for r in all_records if r['date'] == date]

        # Сортируем по времени
        today_records.sort(key=lambda x: x['time'])

        for req in today_records:
            car_info = f"{req['car_brand']} {req['car_model']}"
            master_name = req.get('master_name', 'Не назначен')

            status_icon = {
                'новый': '🆕',
                'в работе': '🔧',
                'выполнен': '✅',
                'отменен': '❌'
            }.get(req['status'], '')

            self.schedule_tree.insert('', 'end', values=(
                req['time'], req['fio'], car_info,
                req['service'], master_name, f"{status_icon} {req['status']}"
            ))

    def show_add_request(self):
        """Показать диалог создания заявки"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Создание заявки")
        dialog.geometry("500x600")
        dialog.transient(self.parent)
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

        # Форма
        form_frame = ttk.Frame(dialog, padding=20)
        form_frame.pack(fill='both', expand=True)

        ttk.Label(form_frame,
                  text="Новая заявка",
                  font=('Segoe UI', 14, 'bold')).pack(pady=(0, 20))

        # Поля формы
        fields = [
            ("ФИО клиента*:", "fio"),
            ("Телефон*:", "phone"),
            ("Email:", "email"),
            ("Марка авто*:", "car_brand"),
            ("Модель авто*:", "car_model"),
            ("Примечания:", "notes")
        ]

        entries = {}

        for label, field in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', pady=5)

            ttk.Label(frame,
                      text=label,
                      width=15).pack(side='left')

            entry = ttk.Entry(frame)
            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            entries[field] = entry

        # Услуга
        service_frame = ttk.Frame(form_frame)
        service_frame.pack(fill='x', pady=5)

        ttk.Label(service_frame,
                  text="Услуга*:",
                  width=15).pack(side='left')

        service_var = tk.StringVar()
        services = self.db.get_services()
        service_names = [f"{s['emoji']} {s['name']}" for s in services]

        service_combo = ttk.Combobox(service_frame,
                                     textvariable=service_var,
                                     values=service_names,
                                     state='readonly')
        service_combo.pack(side='left', fill='x', expand=True, padx=(10, 0))

        if service_names:
            service_combo.current(0)

        # Мастер
        master_frame = ttk.Frame(form_frame)
        master_frame.pack(fill='x', pady=5)

        ttk.Label(master_frame,
                  text="Мастер:",
                  width=15).pack(side='left')

        master_var = tk.StringVar()
        masters = self.db.get_all_users(role='master', available_only=True)
        master_names = ["Не назначать"] + [m['full_name'] for m in masters]

        master_combo = ttk.Combobox(master_frame,
                                    textvariable=master_var,
                                    values=master_names,
                                    state='readonly')
        master_combo.pack(side='left', fill='x', expand=True, padx=(10, 0))

        if master_names:
            master_combo.current(0)

        # Дата и время
        datetime_frame = ttk.Frame(form_frame)
        datetime_frame.pack(fill='x', pady=5)

        # Дата
        date_frame = ttk.Frame(datetime_frame)
        date_frame.pack(side='left', fill='x', expand=True)

        ttk.Label(date_frame,
                  text="Дата*:",
                  width=7).pack(side='left')

        date_var = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        date_entry = DateEntry(date_frame,
                               textvariable=date_var,
                               date_pattern='dd.mm.yyyy',
                               width=10)
        date_entry.pack(side='left', padx=(10, 0))

        # Время
        time_frame = ttk.Frame(datetime_frame)
        time_frame.pack(side='right', fill='x', expand=True)

        ttk.Label(time_frame,
                  text="Время*:",
                  width=7).pack(side='left')

        time_var = tk.StringVar()
        time_combo = ttk.Combobox(time_frame,
                                  textvariable=time_var,
                                  values=self.db.get_available_times(date_var.get()),
                                  state='readonly',
                                  width=8)
        time_combo.pack(side='left', padx=(10, 0))

        if time_combo['values']:
            time_combo.current(0)

        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill='x', pady=20)

        def create_request():
            """Создание заявки"""
            # Проверка обязательных полей
            required = ['fio', 'phone', 'car_brand', 'car_model']
            for field in required:
                if not entries[field].get().strip():
                    messagebox.showerror("Ошибка", f"Заполните поле: {field}")
                    return

            if not service_var.get():
                messagebox.showerror("Ошибка", "Выберите услугу")
                return

            if not date_var.get() or not time_var.get():
                messagebox.showerror("Ошибка", "Выберите дату и время")
                return

            # Получаем ID мастера
            master_name = master_var.get()
            master_id = None
            if master_name != "Не назначать":
                masters = self.db.get_all_users(role='master')
                for master in masters:
                    if master['full_name'] == master_name:
                        master_id = master['id']
                        break

            # Получаем название услуги
            service_name = service_var.get().split(' ', 1)[1] if ' ' in service_var.get() else service_var.get()

            # Создаем заявку
            record_id = self.db.add_record(
                fio=entries['fio'].get().strip(),
                car_brand=entries['car_brand'].get().strip(),
                car_model=entries['car_model'].get().strip(),
                service=service_name,
                date=date_var.get(),
                time=time_var.get(),
                phone=entries['phone'].get().strip(),
                email=entries['email'].get().strip(),
                notes=entries['notes'].get().strip(),
                master_id=master_id
            )

            if record_id:
                messagebox.showinfo("Успех", f"Заявка #{record_id} создана")
                dialog.destroy()
                self.refresh_requests()
                self.refresh_masters()
                self.refresh_schedule()
            else:
                messagebox.showerror("Ошибка", "Не удалось создать заявку. Возможно, это время уже занято.")

        ttk.Button(button_frame,
                   text="Создать",
                   style='Accent.TButton',
                   command=create_request).pack(side='left', padx=(0, 10))

        ttk.Button(button_frame,
                   text="Отмена",
                   command=dialog.destroy).pack(side='left')

    def show_add_master(self):
        """Показать диалог добавления мастера"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление мастера")
        dialog.geometry("400x400")
        dialog.transient(self.parent)
        dialog.grab_set()

        # Форма
        form_frame = ttk.Frame(dialog, padding=20)
        form_frame.pack(fill='both', expand=True)

        ttk.Label(form_frame,
                  text="Новый мастер",
                  font=('Segoe UI', 14, 'bold')).pack(pady=(0, 20))

        # Поля формы
        fields = [
            ("Логин*:", "username"),
            ("Пароль*:", "password", True),
            ("ФИО*:", "full_name"),
            ("Телефон:", "phone"),
            ("Email:", "email")
        ]

        entries = {}

        for label, field, *options in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', pady=8)

            ttk.Label(frame,
                      text=label,
                      width=12).pack(side='left')

            if options and options[0]:  # Пароль
                entry = ttk.Entry(frame, show="*")
            else:
                entry = ttk.Entry(frame)

            entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
            entries[field] = entry

        def add_master():
            """Добавление мастера"""
            data = {field: entries[field].get().strip() for field in entries}

            # Проверка обязательных полей
            required = ['username', 'password', 'full_name']
            for field in required:
                if not data[field]:
                    messagebox.showerror("Ошибка", f"Заполните поле: {field}")
                    return

            if self.db.register_user(data['username'], data['password'], 'master',
                                     data['full_name'], data['phone'], data['email']):
                messagebox.showinfo("Успех", "Мастер добавлен")
                dialog.destroy()
                self.refresh_masters()
            else:
                messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует")

        ttk.Button(form_frame,
                   text="Добавить",
                   style='Accent.TButton',
                   command=add_master).pack(pady=20)

    def assign_selected(self):
        """Назначить выбранную заявку мастеру"""
        selection = self.requests_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заявку для назначения")
            return

        record_id = self.requests_tree.item(selection[0], 'values')[0]

        # Диалог выбора мастера
        dialog = tk.Toplevel(self.parent)
        dialog.title("Назначение мастера")
        dialog.geometry("300x200")
        dialog.transient(self.parent)
        dialog.grab_set()

        ttk.Label(dialog,
                  text="Выберите мастера:",
                  font=('Segoe UI', 12)).pack(pady=20)

        master_var = tk.StringVar()
        masters = self.db.get_all_users(role='master', available_only=True)
        master_names = [m['full_name'] for m in masters]

        if not master_names:
            ttk.Label(dialog,
                      text="Нет свободных мастеров",
                      foreground='red').pack(pady=20)
            return

        master_combo = ttk.Combobox(dialog,
                                    textvariable=master_var,
                                    values=master_names,
                                    state='readonly')
        master_combo.pack(pady=10, padx=20, fill='x')
        master_combo.current(0)

        def assign():
            """Назначение мастера"""
            master_name = master_var.get()
            masters = self.db.get_all_users(role='master')
            master_id = None

            for master in masters:
                if master['full_name'] == master_name:
                    master_id = master['id']
                    break

            if master_id and self.db.assign_to_master(int(record_id), master_id):
                messagebox.showinfo("Успех", "Мастер назначен")
                dialog.destroy()
                self.refresh_requests()
                self.refresh_masters()
            else:
                messagebox.showerror("Ошибка", "Не удалось назначить мастера")

        ttk.Button(dialog,
                   text="Назначить",
                   command=assign).pack(pady=20)

    def complete_selected(self):
        """Завершить выбранную заявку"""
        selection = self.requests_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заявку")
            return

        record_id = self.requests_tree.item(selection[0], 'values')[0]

        if self.db.complete_record(int(record_id)):
            messagebox.showinfo("Успех", "Заявка завершена")
            self.refresh_requests()
            self.refresh_masters()
        else:
            messagebox.showerror("Ошибка", "Не удалось завершить заявку")

    def cancel_selected(self):
        """Отменить выбранную заявку"""
        selection = self.requests_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заявку")
            return

        record_id = self.requests_tree.item(selection[0], 'values')[0]

        if messagebox.askyesno("Подтверждение", "Отменить заявку?"):
            if self.db.delete_record(int(record_id)):
                messagebox.showinfo("Успех", "Заявка отменена")
                self.refresh_requests()
                self.refresh_masters()
                self.refresh_schedule()
            else:
                messagebox.showerror("Ошибка", "Не удалось отменить заявку")

    def delete_master(self):
        """Удаление мастера"""
        selection = self.masters_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите мастера для удаления")
            return

        master_id = self.masters_tree.item(selection[0], 'values')[0]
        master_name = self.masters_tree.item(selection[0], 'values')[1]

        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить мастера {master_name}?"):
            # Проверяем, есть ли у мастера активные заявки
            active_jobs = self.db.get_all_records(status='в работе', master_id=int(master_id))
            if active_jobs:
                messagebox.showerror("Ошибка",
                                     "Нельзя удалить мастера, у которого есть активные заявки. "
                                     "Сначала переназначьте заявки другим мастерам.")
                return

            # Пытаемся удалить
            try:
                if self.db.delete_master(int(master_id)):
                    messagebox.showinfo("Успех", "Мастер удален")
                    self.refresh_masters()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить мастера")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить мастера: {e}")
            # Пытаемся удалить с повторными попытками
            for attempt in range(3):
                try:
                    if self.db.delete_master(int(master_id)):
                        messagebox.showinfo("Успех", "Мастер удален")
                        self.refresh_masters()
                        break
                    else:
                        if attempt == 2:
                            messagebox.showerror("Ошибка", "Не удалось удалить мастера после нескольких попыток")
                        time.sleep(0.1)
                except Exception as e:
                    if attempt == 2:
                        messagebox.showerror("Ошибка", f"Не удалось удалить мастера: {e}")
                    time.sleep(0.1)