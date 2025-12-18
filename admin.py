import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import CarServiceDB
from tkcalendar import DateEntry


class AdminPanel:
    def __init__(self, parent, db, current_user):
        self.parent = parent
        self.db = db
        self.current_user = current_user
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
        records = self.db.get_all_records(status=None if status == 'все' else status)

        for req in records:
            car_info = f"{req['car_brand']} {req['car_model']}"
            master_name = req.get('master_name', 'Не назначен')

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

    def setup_masters_tab(self):
        """Вкладка управления мастерами"""
        frame = ttk.Frame(self.notebook)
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

        # Обновляем список
        self.refresh_masters()

    def refresh_masters(self):
        """Обновление списка мастеров"""
        for item in self.masters_tree.get_children():
            self.masters_tree.delete(item)

        masters = self.db.get_all_users(role='master')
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
            ("Телефон:", "phone"),
            ("Email:", "email")
        ]

        entries = {}

        for i, (label, field, *options) in enumerate(fields):
            frame = ttk.Frame(dialog)
            frame.pack(fill='x', padx=20, pady=5)

            ttk.Label(frame, text=label, width=10).pack(side=tk.LEFT)

            if options and options[0]:  # Пароль
                entry = ttk.Entry(frame, show="*")
            else:
                entry = ttk.Entry(frame)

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

    def delete_master(self):
        """Удаление мастера"""
        selection = self.masters_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите мастера для удаления")
            return

        master_id = self.masters_tree.item(selection[0], 'values')[0]

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить мастера?"):
            # Проверяем, есть ли у мастера активные заявки
            active_jobs = self.db.get_all_records(status='в работе', master_id=int(master_id))
            if active_jobs:
                messagebox.showerror("Ошибка",
                                     "Нельзя удалить мастера, у которого есть активные заявки. "
                                     "Сначала переназначьте заявки другим мастерам.")
                return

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