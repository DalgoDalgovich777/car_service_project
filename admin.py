import tkinter as tk
<<<<<<< HEAD
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from database import CarServiceDB
from tkcalendar import DateEntry
import time
=======
from tkinter import ttk, messagebox
from datetime import datetime
from database import CarServiceDB
from tkcalendar import DateEntry
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327


class AdminPanel:
    def __init__(self, parent, db, current_user):
        self.parent = parent
        self.db = db
        self.current_user = current_user
<<<<<<< HEAD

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
=======
        self.colors = {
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
        self.icons = {
            'car': '🚗', 'wrench': '🛠️', 'calendar': '📅',
            'clock': '⏰', 'user': '👤', 'phone': '📱',
            'email': '📧', 'search': '🔍', 'edit': '✏️',
            'delete': '🗑️', 'stats': '📊', 'save': '💾',
            'refresh': '🔄', 'add': '➕', 'assign': '👨‍🔧'
        }

        # Переменные для формы добавления заявки
        self.form_vars = {}
        self.date_var = None
        self.time_var = None
        self.service_var = None

        self.setup_ui()

    def setup_ui(self):
        """Настройка интерфейса администратора"""
        # Вкладки
        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Создаем вкладки
        self.setup_new_requests_tab()
        self.setup_all_requests_tab()
        self.setup_add_request_tab()
        self.setup_masters_tab()
        self.setup_statistics_tab()

    def setup_new_requests_tab(self):
        """Вкладка новых заявок"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['add']} Новые заявки")

        # Заголовок
        ttk.Label(frame, text="Новые заявки (требуют назначения мастера)",
                  font=('Segoe UI', 14, 'bold')).pack(pady=10)

        # Таблица заявок
        columns = ('id', 'date', 'time', 'fio', 'phone', 'car', 'service')
        self.new_requests_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        columns_config = [
            ('ID', 50),
            ('📅 Дата', 100),
            ('⏰ Время', 80),
            ('👤 Клиент', 150),
            ('📱 Телефон', 120),
            ('🚙 Авто', 150),
            ('🛠️ Услуга', 200)
        ]

        for (text, width), col in zip(columns_config, columns):
            self.new_requests_tree.heading(col, text=text)
            self.new_requests_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.new_requests_tree.yview)
        self.new_requests_tree.configure(yscroll=scrollbar.set)

        self.new_requests_tree.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill='y')

        # Панель назначения
        assign_frame = ttk.Frame(frame)
        assign_frame.pack(fill='x', pady=10)

        ttk.Label(assign_frame, text="Назначить мастеру:").pack(side=tk.LEFT, padx=5)

        self.master_var = tk.StringVar()
        masters = self.db.get_all_users(role='master')
        master_names = [f"{m['full_name']} ({m['username']})" for m in masters]

        self.master_combo = ttk.Combobox(assign_frame, textvariable=self.master_var,
                                         values=master_names, state='readonly')
        self.master_combo.pack(side=tk.LEFT, fill='x', expand=True, padx=5)

        ttk.Button(assign_frame, text=f"{self.icons['assign']} Назначить",
                   command=self.assign_request).pack(side=tk.LEFT, padx=5)

        # Обновляем список заявок
        self.refresh_new_requests()

    def setup_add_request_tab(self):
        """Вкладка добавления новой заявки"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['add']} Добавить заявку")

        # Заголовок
        ttk.Label(frame, text="Добавление новой заявки",
                  font=('Segoe UI', 14, 'bold')).pack(pady=10)

        # Контейнер формы
        form_frame = ttk.Frame(frame)
        form_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Создаем форму
        self.setup_request_form(form_frame)

        # Кнопки формы
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill='x', pady=20, padx=20)

        ttk.Button(button_frame, text=f"{self.icons['save']} Создать заявку",
                   command=self.submit_request,
                   style='Success.TButton').pack(side=tk.LEFT, fill='x', expand=True, padx=(0, 10))

        ttk.Button(button_frame, text="Очистить форму",
                   command=self.clear_request_form).pack(side=tk.RIGHT, fill='x', expand=True)

    def setup_request_form(self, parent):
        """Настройка формы добавления заявки"""
        # Поля формы
        fields = [
            ("ФИО клиента:", "fio", True),
            ("Телефон:", "phone", True),
            ("Email:", "email", False),
            ("Марка авто:", "car_brand", True),
            ("Модель авто:", "car_model", True),
            ("Примечания:", "notes", False)
        ]

        row = 0
        for label_text, field_name, required in fields:
            frame = ttk.Frame(parent)
            frame.grid(row=row, column=0, sticky='ew', pady=8)

            ttk.Label(frame, text=f"{label_text}{' *' if required else ''}",
                      font=('Segoe UI', 10)).pack(side=tk.LEFT, anchor='w')

            var = tk.StringVar()
            entry = ttk.Entry(frame, textvariable=var, font=('Segoe UI', 10))
            entry.pack(side=tk.RIGHT, fill='x', expand=True, padx=(10, 0))

            self.form_vars[field_name] = var
            row += 1

        # Вид обслуживания
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=0, sticky='ew', pady=8)
        row += 1

        ttk.Label(frame, text="Вид обслуживания *:",
                  font=('Segoe UI', 10)).pack(side=tk.LEFT, anchor='w')

        self.service_var = tk.StringVar()
        services = self.db.get_services()
        service_names = [f"{s['emoji']} {s['name']} ({s['duration']} мин)" for s in services]

        self.service_combo = ttk.Combobox(frame, textvariable=self.service_var,
                                          values=service_names, font=('Segoe UI', 10),
                                          state='readonly')
        self.service_combo.pack(side=tk.RIGHT, fill='x', expand=True, padx=(10, 0))

        if service_names:
            self.service_combo.current(0)

        # Дата и время
        date_time_frame = ttk.Frame(parent)
        date_time_frame.grid(row=row, column=0, sticky='ew', pady=8)
        row += 1

        # Дата
        date_frame = ttk.Frame(date_time_frame)
        date_frame.pack(side=tk.LEFT, fill='x', expand=True)

        ttk.Label(date_frame, text="Дата *:",
                  font=('Segoe UI', 10)).pack(anchor='w')

        self.date_var = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        self.date_entry = DateEntry(date_frame,
                                    textvariable=self.date_var,
                                    date_pattern='dd.mm.yyyy',
                                    font=('Segoe UI', 10))
        self.date_entry.pack(fill='x', pady=5)
        self.date_entry.bind('<<DateEntrySelected>>', self.update_available_times)

        # Время
        time_frame = ttk.Frame(date_time_frame)
        time_frame.pack(side=tk.RIGHT, fill='x', expand=True, padx=(10, 0))

        ttk.Label(time_frame, text="Время *:",
                  font=('Segoe UI', 10)).pack(anchor='w')

        self.time_var = tk.StringVar()
        self.time_combo = ttk.Combobox(time_frame,
                                       textvariable=self.time_var,
                                       font=('Segoe UI', 10),
                                       state='readonly')
        self.time_combo.pack(fill='x', pady=5)

        # Обновляем доступное время
        self.update_available_times()

    def update_available_times(self, event=None):
        """Обновление доступного времени"""
        if self.date_var:
            date = self.date_var.get()
            if date:
                available_times = self.db.get_available_times(date)
                self.time_combo['values'] = available_times
                if available_times:
                    self.time_combo.current(0)
                else:
                    self.time_var.set("")
                    messagebox.showwarning("Внимание",
                                           "На выбранную дату все время занято. Выберите другую дату.")

    def validate_request_form(self):
        """Валидация формы добавления заявки"""
        errors = []

        # Проверка обязательных полей
        required_fields = ['fio', 'phone', 'car_brand', 'car_model']
        for field in required_fields:
            if not self.form_vars[field].get().strip():
                errors.append(f"Заполните поле: {field.replace('_', ' ')}")

        # Проверка телефона
        phone = self.form_vars['phone'].get().strip()
        if phone and not any(c.isdigit() for c in phone):
            errors.append("Некорректный номер телефона")

        # Проверка даты и времени
        if not self.date_var.get() or not self.time_var.get():
            errors.append("Выберите дату и время")
        else:
            try:
                selected_date = datetime.strptime(self.date_var.get(), "%d.%m.%Y")
                if selected_date < datetime.now().replace(hour=0, minute=0, second=0, microsecond=0):
                    errors.append("Дата не может быть в прошлом")
            except ValueError:
                errors.append("Некорректный формат даты")

        # Проверка услуги
        if not self.service_var.get():
            errors.append("Выберите вид обслуживания")

        return errors

    def submit_request(self):
        """Обработка отправки формы"""
        errors = self.validate_request_form()
        if errors:
            messagebox.showerror("Ошибка", "\n".join(errors))
            return

        # Извлекаем название услуги из строки с эмодзи
        service_text = self.service_var.get()
        service_name = service_text.split(' ', 1)[1].split(' (', 1)[0] if ' ' in service_text else service_text

        # Добавление записи
        record_id = self.db.add_record(
            fio=self.form_vars['fio'].get().strip(),
            car_brand=self.form_vars['car_brand'].get().strip(),
            car_model=self.form_vars['car_model'].get().strip(),
            service=service_name,
            date=self.date_var.get(),
            time=self.time_var.get(),
            phone=self.form_vars['phone'].get().strip(),
            email=self.form_vars['email'].get().strip(),
            notes=self.form_vars['notes'].get().strip()
        )

        if record_id:
            messagebox.showinfo("Успех",
                                f"✅ Заявка успешно создана!\nID заявки: {record_id}\n\n"
                                f"Клиент: {self.form_vars['fio'].get().strip()}\n"
                                f"Дата: {self.date_var.get()}\n"
                                f"Время: {self.time_var.get()}\n"
                                f"Услуга: {service_name}")

            self.clear_request_form()

            # Переключаемся на вкладку новых заявок
            self.notebook.select(0)
            self.refresh_new_requests()
        else:
            messagebox.showerror("Ошибка",
                                 "Не удалось создать заявку. Возможно, это время уже занято.")

    def clear_request_form(self):
        """Очистка формы добавления заявки"""
        for var in self.form_vars.values():
            var.set("")

        # Сбрасываем комбобокс услуг
        services = self.db.get_services()
        service_names = [f"{s['emoji']} {s['name']} ({s['duration']} мин)" for s in services]

        if service_names:
            self.service_combo['values'] = service_names
            self.service_combo.current(0)

        self.date_var.set(datetime.now().strftime("%d.%m.%Y"))
        self.update_available_times()

    def refresh_new_requests(self):
        """Обновление списка новых заявок"""
        for item in self.new_requests_tree.get_children():
            self.new_requests_tree.delete(item)

        new_requests = self.db.get_all_records(status='новый')
        for req in new_requests:
            car_info = f"{req['car_brand']} {req['car_model']}"
            self.new_requests_tree.insert('', 'end', values=(
                req['id'], req['date'], req['time'], req['fio'],
                req['phone'], car_info, req['service']
            ))

    def assign_request(self):
        """Назначение заявки мастеру"""
        selection = self.new_requests_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заявку для назначения")
            return

        if not self.master_var.get():
            messagebox.showwarning("Внимание", "Выберите мастера")
            return

        record_id = self.new_requests_tree.item(selection[0], 'values')[0]

        # Получаем ID мастера
        master_name = self.master_var.get().split(' (')[0]
        masters = self.db.get_all_users(role='master')
        master_id = None
        for master in masters:
            if master['full_name'] == master_name:
                master_id = master['id']
                break

        if not master_id:
            messagebox.showerror("Ошибка", "Мастер не найден")
            return

        if self.db.assign_to_master(int(record_id), master_id):
            messagebox.showinfo("Успех", "Заявка успешно назначена мастеру")
            self.refresh_new_requests()
        else:
            messagebox.showerror("Ошибка", "Не удалось назначить заявку")

    def setup_all_requests_tab(self):
        """Вкладка всех заявок"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['search']} Все заявки")

        # Панель фильтров
        filter_frame = ttk.Frame(frame)
        filter_frame.pack(fill='x', pady=5)

        ttk.Label(filter_frame, text="Статус:").pack(side=tk.LEFT, padx=5)

        self.status_filter_var = tk.StringVar(value="все")
        statuses = [("Все", "все"), ("Новые", "новый"), ("В работе", "в работе"),
                    ("Выполнены", "выполнен"), ("Отменены", "отменен")]

        for text, value in statuses:
            ttk.Radiobutton(filter_frame, text=text, variable=self.status_filter_var,
                            value=value, command=self.refresh_all_requests).pack(side=tk.LEFT, padx=2)

        # Таблица всех заявок
        columns = ('id', 'date', 'time', 'fio', 'phone', 'car', 'service', 'status', 'master')
        self.all_requests_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        columns_config = [
            ('ID', 50), ('📅 Дата', 100), ('⏰ Время', 80),
            ('👤 Клиент', 150), ('📱 Телефон', 120), ('🚙 Авто', 120),
            ('🛠️ Услуга', 150), ('Статус', 100), ('Мастер', 120)
        ]

        for (text, width), col in zip(columns_config, columns):
            self.all_requests_tree.heading(col, text=text)
            self.all_requests_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.all_requests_tree.yview)
        self.all_requests_tree.configure(yscroll=scrollbar.set)

        self.all_requests_tree.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill='y')

        # Кнопки управления
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=5)

        ttk.Button(btn_frame, text="Отменить заявку",
                   command=self.cancel_request).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Обновить",
                   command=self.refresh_all_requests).pack(side=tk.LEFT, padx=2)

        # Обновляем список
        self.refresh_all_requests()

    def refresh_all_requests(self):
        """Обновление списка всех заявок"""
        for item in self.all_requests_tree.get_children():
            self.all_requests_tree.delete(item)

        status = self.status_filter_var.get()
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        records = self.db.get_all_records(status=None if status == 'все' else status)

        for req in records:
            car_info = f"{req['car_brand']} {req['car_model']}"
            master_name = req.get('master_name', 'Не назначен')

<<<<<<< HEAD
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
=======
            self.all_requests_tree.insert('', 'end', values=(
                req['id'], req['date'], req['time'], req['fio'],
                req['phone'], car_info, req['service'],
                req['status'], master_name
            ))

    def cancel_request(self):
        """Отмена заявки"""
        selection = self.all_requests_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите заявку для отмены")
            return

        record_id = self.all_requests_tree.item(selection[0], 'values')[0]

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите отменить заявку?"):
            if self.db.delete_record(int(record_id)):
                messagebox.showinfo("Успех", "Заявка отменена")
                self.refresh_all_requests()
            else:
                messagebox.showerror("Ошибка", "Не удалось отменить заявку")
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

    def setup_masters_tab(self):
        """Вкладка управления мастерами"""
        frame = ttk.Frame(self.notebook)
<<<<<<< HEAD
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
=======
        self.notebook.add(frame, text=f"{self.icons['user']} Мастера")

        # Таблица мастеров
        columns = ('id', 'username', 'full_name', 'phone', 'email', 'created_at')
        self.masters_tree = ttk.Treeview(frame, columns=columns, show='headings', height=10)

        columns_config = [
            ('ID', 50), ('Логин', 100), ('ФИО', 150),
            ('Телефон', 120), ('Email', 150), ('Дата регистрации', 120)
        ]

        for (text, width), col in zip(columns_config, columns):
            self.masters_tree.heading(col, text=text)
            self.masters_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.masters_tree.yview)
        self.masters_tree.configure(yscroll=scrollbar.set)

        self.masters_tree.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill='y')

        # Кнопки управления
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill='x', pady=5)

        ttk.Button(btn_frame, text="Добавить мастера",
                   command=self.show_add_master_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Удалить мастера",
                   command=self.delete_master).pack(side=tk.LEFT, padx=2)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Обновляем список
        self.refresh_masters()

    def refresh_masters(self):
        """Обновление списка мастеров"""
        for item in self.masters_tree.get_children():
            self.masters_tree.delete(item)

        masters = self.db.get_all_users(role='master')
<<<<<<< HEAD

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
=======
        for master in masters:
            self.masters_tree.insert('', 'end', values=(
                master['id'], master['username'], master['full_name'],
                master['phone'], master['email'], master['created_at'][:10]
            ))

    def show_add_master_dialog(self):
        """Диалог добавления мастера"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление мастера")
        dialog.geometry("400x300")
        dialog.transient(self.parent)
        dialog.grab_set()

        ttk.Label(dialog, text="Добавление нового мастера", font=('Segoe UI', 12, 'bold')).pack(pady=10)

        fields = [
            ("Логин:", "username"),
            ("Пароль:", "password", True),
            ("ФИО:", "full_name"),
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            ("Телефон:", "phone"),
            ("Email:", "email")
        ]

        entries = {}

<<<<<<< HEAD
        for label, field, *options in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', pady=8)

            ttk.Label(frame,
                      text=label,
                      width=12).pack(side='left')
=======
        for i, (label, field, *options) in enumerate(fields):
            frame = ttk.Frame(dialog)
            frame.pack(fill='x', padx=20, pady=5)

            ttk.Label(frame, text=label, width=10).pack(side=tk.LEFT)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

            if options and options[0]:  # Пароль
                entry = ttk.Entry(frame, show="*")
            else:
                entry = ttk.Entry(frame)

<<<<<<< HEAD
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
=======
            entry.pack(side=tk.LEFT, fill='x', expand=True)
            entries[field] = entry

        def add_master():
            data = {field: entries[field].get() for field in entries}

            if not all(data.values()):
                messagebox.showerror("Ошибка", "Все поля обязательны для заполнения")
                return

            if self.db.register_user(data['username'], data['password'], 'master',
                                     data['full_name'], data['phone'], data['email']):
                messagebox.showinfo("Успех", "Мастер успешно добавлен")
                self.refresh_masters()
                dialog.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить мастера")

        ttk.Button(dialog, text="Добавить", command=add_master).pack(pady=20)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

    def delete_master(self):
        """Удаление мастера"""
        selection = self.masters_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите мастера для удаления")
            return

        master_id = self.masters_tree.item(selection[0], 'values')[0]
<<<<<<< HEAD
        master_name = self.masters_tree.item(selection[0], 'values')[1]

        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить мастера {master_name}?"):
=======

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить мастера?"):
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
            # Проверяем, есть ли у мастера активные заявки
            active_jobs = self.db.get_all_records(status='в работе', master_id=int(master_id))
            if active_jobs:
                messagebox.showerror("Ошибка",
                                     "Нельзя удалить мастера, у которого есть активные заявки. "
                                     "Сначала переназначьте заявки другим мастерам.")
                return

<<<<<<< HEAD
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
=======
            try:
                with self.db.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM users WHERE id = ?", (master_id,))
                    conn.commit()

                    messagebox.showinfo("Успех", "Мастер удален")
                    self.refresh_masters()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить мастера: {e}")

    def setup_statistics_tab(self):
        """Вкладка статистики"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['stats']} Статистика")

        # Получаем статистику
        stats = self.db.get_statistics()

        # Отображаем статистику
        stats_text = f"""
        📊 Общая статистика:

        Всего заявок: {stats['total']}
        Выполнено: {stats['completed']}
        Отменено: {stats['cancelled']}
        Уникальных марок авто: {stats['unique_brands']}

        ⏰ Сегодня:
        Записей на сегодня: {self.db.get_today_records_count()}

        👨‍🔧 Мастера:
        Всего мастеров: {len(self.db.get_all_users(role='master'))}

        📈 Активность:
        Новых заявок: {len(self.db.get_all_records(status='новый'))}
        Заявок в работе: {len(self.db.get_all_records(status='в работе'))}
        """

        text_widget = tk.Text(frame, height=20, width=60, font=('Segoe UI', 11))
        text_widget.pack(pady=20, padx=20, fill='both', expand=True)
        text_widget.insert('1.0', stats_text)
        text_widget.config(state='disabled')

        # Кнопка обновления
        ttk.Button(frame, text="Обновить статистику",
                   command=lambda: self.update_stats_display(text_widget)).pack(pady=10)

    def update_stats_display(self, text_widget):
        """Обновление отображения статистики"""
        stats = self.db.get_statistics()

        stats_text = f"""
        📊 Общая статистика:

        Всего заявок: {stats['total']}
        Выполнено: {stats['completed']}
        Отменено: {stats['cancelled']}
        Уникальных марок авто: {stats['unique_brands']}

        ⏰ Сегодня:
        Записей на сегодня: {self.db.get_today_records_count()}

        👨‍🔧 Мастера:
        Всего мастеров: {len(self.db.get_all_users(role='master'))}

        📈 Активность:
        Новых заявок: {len(self.db.get_all_records(status='новый'))}
        Заявок в работе: {len(self.db.get_all_records(status='в работе'))}
        """

        text_widget.config(state='normal')
        text_widget.delete('1.0', tk.END)
        text_widget.insert('1.0', stats_text)
        text_widget.config(state='disabled')
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
