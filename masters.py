import tkinter as tk
<<<<<<< HEAD
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from database import CarServiceDB
import queue
import threading
=======
from tkinter import ttk, messagebox
from datetime import datetime
from database import CarServiceDB
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327


class MasterPanel:
    def __init__(self, parent, db, current_user):
        self.parent = parent
        self.db = db
        self.current_user = current_user
<<<<<<< HEAD

        # Очередь для безопасного обновления интерфейса из другого потока
        self.update_queue = queue.Queue()

        # Настройка стилей
        self.setup_styles()

        self.setup_ui()

        # Запускаем обработчик обновлений интерфейса
        self.check_updates()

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

    def setup_ui(self):
        """Настройка интерфейса мастера"""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.pack(fill='both', expand=True)

        # Заголовок с информацией о мастере
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 15))

        # Информация о мастере
        info_frame = ttk.LabelFrame(header_frame, text="👨‍🔧 Мой профиль", padding=10)
        info_frame.pack(side='left', fill='x', expand=True)

        self.info_text = tk.StringVar()
        self.update_info_text()

        ttk.Label(info_frame,
                  textvariable=self.info_text,
                  justify='left',
                  font=('Segoe UI', 10)).pack()

        # Кнопка смены статуса
        self.status_var = tk.BooleanVar(value=self.current_user.get('is_available', True))
        self.status_btn = ttk.Button(header_frame,
                                     text="🟢 Свободен" if self.status_var.get() else "🔴 Занят",
                                     command=self.toggle_status)
        self.status_btn.pack(side='right', padx=(10, 0))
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
            'complete': '✅', 'refresh': '🔄'
        }

        self.setup_ui()

    def setup_ui(self):
        """Настройка интерфейса мастера"""
        # Основной контейнер
        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Информация о мастере
        info_frame = ttk.LabelFrame(main_frame, text=f"👨‍🔧 Мастер: {self.current_user['full_name']}")
        info_frame.pack(fill='x', pady=(0, 10))

        info_text = f"""
        Логин: {self.current_user['username']}
        Телефон: {self.current_user.get('phone', 'не указан')}
        Email: {self.current_user.get('email', 'не указан')}
        """

        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack(padx=10, pady=10)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Вкладки
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)

        # Создаем вкладки
        self.setup_current_jobs_tab()
<<<<<<< HEAD
        self.setup_schedule_tab()
        self.setup_completed_jobs_tab()

    def update_info_text(self):
        """Обновление текста информации о мастере"""
        info = f"""
        ФИО: {self.current_user['full_name']}
        Логин: {self.current_user['username']}
        Телефон: {self.current_user.get('phone', 'не указан')}
        Email: {self.current_user.get('email', 'не указан')}
        Статус: {'🟢 Свободен' if self.current_user.get('is_available') else '🔴 Занят'}
        """
        self.info_text.set(info)

    def toggle_status(self):
        """Переключение статуса мастера в отдельном потоке"""
        new_status = not self.status_var.get()

        def update_status():
            try:
                if self.db.update_master_availability(self.current_user['id'], new_status):
                    # Обновляем данные пользователя в основном потоке
                    self.update_queue.put(('update_user_status', new_status))
                else:
                    self.update_queue.put(('error', "Не удалось изменить статус"))
            except Exception as e:
                self.update_queue.put(('error', f"Ошибка: {str(e)}"))

        # Запускаем в отдельном потоке
        thread = threading.Thread(target=update_status, daemon=True)
        thread.start()

    def check_updates(self):
        """Проверка и обработка обновлений из очереди"""
        try:
            while True:
                update_type, data = self.update_queue.get_nowait()

                if update_type == 'update_user_status':
                    new_status = data
                    self.status_var.set(new_status)
                    self.current_user['is_available'] = new_status
                    new_text = "🟢 Свободен" if new_status else "🔴 Занят"
                    self.status_btn.config(text=new_text)
                    self.update_info_text()
                    messagebox.showinfo("Успех", f"Статус изменен на {'свободен' if new_status else 'занят'}")

                elif update_type == 'error':
                    messagebox.showerror("Ошибка", data)

                elif update_type == 'success':
                    messagebox.showinfo("Успех", data)
                    self.refresh_all_data()

                elif update_type == 'refresh_all':
                    self.refresh_all_data()

        except queue.Empty:
            pass

        # Планируем следующую проверку через 100мс
        self.parent.after(100, self.check_updates)

    def refresh_all_data(self):
        """Обновление всех данных"""
        self.refresh_current_jobs()
        self.refresh_completed_jobs()
        self.refresh_master_schedule()

    def setup_current_jobs_tab(self):
        """Вкладка текущих работ"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="🔧 Текущие работы")

        # Таблица текущих работ
        columns = ('id', 'date', 'time', 'client', 'phone', 'car', 'service', 'notes')
        self.current_tree = ttk.Treeview(frame, columns=columns, show='headings', height=12)

        headers = [
            ('ID', 50), ('Дата', 90), ('Время', 70),
            ('Клиент', 120), ('Телефон', 100), ('Авто', 120),
            ('Услуга', 150), ('Примечания', 200)
        ]

        for (text, width), col in zip(headers, columns):
            self.current_tree.heading(col, text=text, anchor='w')
            self.current_tree.column(col, width=width, anchor='w')

        # Скроллбар
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.current_tree.yview)
        self.current_tree.configure(yscrollcommand=scrollbar.set)

        self.current_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Панель действий
        action_frame = ttk.Frame(frame)
        action_frame.pack(fill='x', pady=5)

        ttk.Button(action_frame,
                   text="✅ Завершить",
                   command=self.complete_selected_job).pack(side='left', padx=2)

        ttk.Button(action_frame,
                   text="🔄 Обновить",
                   command=self.refresh_current_jobs).pack(side='left', padx=2)
=======
        self.setup_completed_jobs_tab()

    def setup_current_jobs_tab(self):
        """Вкладка текущих работ"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['wrench']} Текущие работы")

        # Таблица текущих работ
        columns = ('id', 'date', 'time', 'fio', 'phone', 'car', 'service', 'notes')
        self.current_jobs_tree = ttk.Treeview(frame, columns=columns, show='headings', height=12)

        columns_config = [
            ('ID', 50), ('📅 Дата', 100), ('⏰ Время', 80),
            ('👤 Клиент', 150), ('📱 Телефон', 120), ('🚙 Авто', 150),
            ('🛠️ Услуга', 200), ('Примечания', 200)
        ]

        for (text, width), col in zip(columns_config, columns):
            self.current_jobs_tree.heading(col, text=text)
            self.current_jobs_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.current_jobs_tree.yview)
        self.current_jobs_tree.configure(yscroll=scrollbar.set)

        self.current_jobs_tree.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill='y')

        # Панель управления
        control_frame = ttk.Frame(frame)
        control_frame.pack(fill='x', pady=10)

        ttk.Button(control_frame, text=f"{self.icons['complete']} Отметить как выполненное",
                   command=self.complete_job).pack(side=tk.LEFT, padx=5)

        ttk.Button(control_frame, text=f"{self.icons['refresh']} Обновить",
                   command=self.refresh_all_tabs).pack(side=tk.LEFT, padx=5)
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327

        # Обновляем список
        self.refresh_current_jobs()

    def refresh_current_jobs(self):
        """Обновление списка текущих работ"""
<<<<<<< HEAD
        for item in self.current_tree.get_children():
            self.current_tree.delete(item)

=======
        for item in self.current_jobs_tree.get_children():
            self.current_jobs_tree.delete(item)

        # Получаем заявки, которые назначены этому мастеру и имеют статус "в работе"
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        current_jobs = self.db.get_all_records(status='в работе', master_id=self.current_user['id'])

        for job in current_jobs:
            car_info = f"{job['car_brand']} {job['car_model']}"
<<<<<<< HEAD
            notes = job.get('notes', '')
            if len(notes) > 50:
                notes = notes[:50] + '...'

            self.current_tree.insert('', 'end', values=(
=======
            notes = job.get('notes', '')[:50] + '...' if len(job.get('notes', '')) > 50 else job.get('notes', '')

            self.current_jobs_tree.insert('', 'end', values=(
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
                job['id'], job['date'], job['time'], job['fio'],
                job['phone'], car_info, job['service'], notes
            ))

<<<<<<< HEAD
    def setup_schedule_tab(self):
        """Вкладка расписания"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="📅 Мое расписание")

        # Выбор даты
        date_frame = ttk.Frame(frame)
        date_frame.pack(fill='x', pady=(0, 10))

        ttk.Label(date_frame, text="Дата:").pack(side='left')
        self.master_date_var = tk.StringVar(value=datetime.now().strftime("%d.%m.%Y"))

        from tkcalendar import DateEntry
        self.master_date_entry = DateEntry(date_frame,
                                           textvariable=self.master_date_var,
                                           date_pattern='dd.mm.yyyy',
                                           width=12)
        self.master_date_entry.pack(side='left', padx=5)

        ttk.Button(date_frame,
                   text="Показать",
                   command=self.refresh_master_schedule).pack(side='left')

        # Таблица расписания
        columns = ('time', 'client', 'car', 'service', 'status')
        self.schedule_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        headers = [
            ('Время', 80), ('Клиент', 120), ('Авто', 120),
            ('Услуга', 150), ('Статус', 100)
        ]

        for (text, width), col in zip(headers, columns):
            self.schedule_tree.heading(col, text=text, anchor='w')
            self.schedule_tree.column(col, width=width, anchor='w')

        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscrollcommand=scrollbar.set)

        self.schedule_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Обновляем расписание
        self.refresh_master_schedule()

    def refresh_master_schedule(self):
        """Обновление расписания мастера"""
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)

        date = self.master_date_var.get()
        schedule = self.db.get_master_schedule(self.current_user['id'], date)

        for job in schedule:
            car_info = f"{job['car_brand']} {job['car_model']}"

            status_icon = {
                'новый': '🆕',
                'в работе': '🔧',
                'выполнен': '✅',
                'отменен': '❌'
            }.get(job['status'], '')

            self.schedule_tree.insert('', 'end', values=(
                job['time'], job['fio'], car_info,
                job['service'], f"{status_icon} {job['status']}"
            ))

    def setup_completed_jobs_tab(self):
        """Вкладка выполненных работ"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="✅ Выполненные работы")

        # Таблица выполненных работ
        columns = ('id', 'date', 'client', 'car', 'service', 'notes')
        self.completed_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        headers = [
            ('ID', 50), ('Дата', 90), ('Клиент', 120),
            ('Авто', 120), ('Услуга', 150), ('Заметки', 200)
        ]

        for (text, width), col in zip(headers, columns):
            self.completed_tree.heading(col, text=text, anchor='w')
            self.completed_tree.column(col, width=width, anchor='w')

        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=self.completed_tree.yview)
        self.completed_tree.configure(yscrollcommand=scrollbar.set)

        self.completed_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Обновляем список
        self.refresh_completed_jobs()

    def refresh_completed_jobs(self):
        """Обновление списка выполненных работ"""
        for item in self.completed_tree.get_children():
            self.completed_tree.delete(item)

        completed_jobs = self.db.get_all_records(status='выполнен', master_id=self.current_user['id'])

        for job in completed_jobs:
            car_info = f"{job['car_brand']} {job['car_model']}"
            notes = job.get('master_notes', '')
            if len(notes) > 50:
                notes = notes[:50] + '...'

            self.completed_tree.insert('', 'end', values=(
                job['id'], job['date'], job['fio'],
                car_info, job['service'], notes
            ))

    def complete_selected_job(self):
        """Завершить выбранную работу"""
        selection = self.current_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите работу для завершения")
            return

        record_id = self.current_tree.item(selection[0], 'values')[0]

        # Диалог для заметок
=======
    def refresh_all_tabs(self):
        """Обновление всех вкладок"""
        self.refresh_current_jobs()
        self.refresh_completed_jobs()

    def complete_job(self):
        """Отметка работы как выполненной"""
        selection = self.current_jobs_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите работу для отметки о выполнении")
            return

        record_id = self.current_jobs_tree.item(selection[0], 'values')[0]

        # Диалог для добавления заметок
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
        dialog = tk.Toplevel(self.parent)
        dialog.title("Завершение работы")
        dialog.geometry("400x300")
        dialog.transient(self.parent)
        dialog.grab_set()

<<<<<<< HEAD
        ttk.Label(dialog,
                  text="Добавьте заметки о работе:",
                  font=('Segoe UI', 12)).pack(pady=10)

        notes_text = scrolledtext.ScrolledText(dialog, height=8, width=40)
        notes_text.pack(padx=20, pady=10, fill='both', expand=True)

        def complete():
            """Завершение работы в отдельном потоке"""
            master_notes = notes_text.get('1.0', tk.END).strip()

            def complete_in_thread():
                try:
                    if self.db.complete_record(int(record_id), master_notes):
                        self.update_queue.put(('success', "Работа успешно завершена"))
                        self.update_queue.put(('refresh_all', None))
                    else:
                        self.update_queue.put(('error', "Не удалось завершить работу"))
                except Exception as e:
                    self.update_queue.put(('error', f"Ошибка при завершении работы: {str(e)}"))

            # Запускаем в отдельном потоке
            thread = threading.Thread(target=complete_in_thread, daemon=True)
            thread.start()

            # Закрываем диалог через 100мс
            dialog.after(100, dialog.destroy)

        ttk.Button(dialog,
                   text="Завершить",
                   command=complete).pack(pady=10)
=======
        ttk.Label(dialog, text="Добавьте заметки о выполненной работе",
                  font=('Segoe UI', 12, 'bold')).pack(pady=10)

        ttk.Label(dialog, text="Заметки мастера:").pack(anchor='w', padx=20)

        notes_text = tk.Text(dialog, height=8, width=40)
        notes_text.pack(padx=20, pady=5, fill='both', expand=True)

        def mark_completed():
            master_notes = notes_text.get('1.0', tk.END).strip()

            if self.db.complete_record(int(record_id), master_notes):
                messagebox.showinfo("Успех", "Работа отмечена как выполненная")
                self.refresh_all_tabs()  # Обновляем обе вкладки
                dialog.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось отметить работу как выполненную")

        ttk.Button(dialog, text="Завершить работу", command=mark_completed).pack(pady=10)

    def setup_completed_jobs_tab(self):
        """Вкладка выполненных работ"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=f"{self.icons['complete']} Выполненные работы")

        # Таблица выполненных работ
        columns = ('id', 'date', 'time', 'fio', 'car', 'service', 'master_notes', 'completed_date')
        self.completed_jobs_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        columns_config = [
            ('ID', 50), ('📅 Дата', 100), ('⏰ Время', 80),
            ('👤 Клиент', 150), ('🚙 Авто', 120), ('🛠️ Услуга', 150),
            ('Заметки мастера', 200), ('Дата завершения', 120)
        ]

        for (text, width), col in zip(columns_config, columns):
            self.completed_jobs_tree.heading(col, text=text)
            self.completed_jobs_tree.column(col, width=width)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.completed_jobs_tree.yview)
        self.completed_jobs_tree.configure(yscroll=scrollbar.set)

        self.completed_jobs_tree.pack(side=tk.LEFT, fill='both', expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill='y')

        # Обновляем список
        self.refresh_completed_jobs()

    def refresh_completed_jobs(self):
        """Обновление списка выполненных работ"""
        for item in self.completed_jobs_tree.get_children():
            self.completed_jobs_tree.delete(item)

        # Получаем заявки, которые назначены этому мастеру и имеют статус "выполнен"
        completed_jobs = self.db.get_all_records(status='выполнен', master_id=self.current_user['id'])

        for job in completed_jobs:
            car_info = f"{job['car_brand']} {job['car_model']}"
            master_notes = job.get('master_notes', '')[:50] + '...' if len(
                job.get('master_notes', '')) > 50 else job.get('master_notes', '')

            # Используем timestamp из записи как дату завершения
            completed_date = "Не указано"
            if job.get('timestamp'):
                try:
                    # Преобразуем ISO строку в читаемый формат
                    dt = datetime.fromisoformat(job['timestamp'])
                    completed_date = dt.strftime("%d.%m.%Y %H:%M")
                except (ValueError, TypeError):
                    completed_date = job['timestamp'][:10]  # Берем первые 10 символов

            self.completed_jobs_tree.insert('', 'end', values=(
                job['id'], job['date'], job['time'], job['fio'],
                car_info, job['service'], master_notes, completed_date
            ))
>>>>>>> cdef26b86326897fa9e29960ded301ce9c817327
