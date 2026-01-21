import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from database import CarServiceDB
import queue
import threading


class MasterPanel:
    def __init__(self, parent, db, current_user):
        self.parent = parent
        self.db = db
        self.current_user = current_user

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

        # Вкладки
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)

        # Создаем вкладки
        self.setup_current_jobs_tab()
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

        # Обновляем список
        self.refresh_current_jobs()

    def refresh_current_jobs(self):
        """Обновление списка текущих работ"""
        for item in self.current_tree.get_children():
            self.current_tree.delete(item)

        current_jobs = self.db.get_all_records(status='в работе', master_id=self.current_user['id'])

        for job in current_jobs:
            car_info = f"{job['car_brand']} {job['car_model']}"
            notes = job.get('notes', '')
            if len(notes) > 50:
                notes = notes[:50] + '...'

            self.current_tree.insert('', 'end', values=(
                job['id'], job['date'], job['time'], job['fio'],
                job['phone'], car_info, job['service'], notes
            ))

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
        dialog = tk.Toplevel(self.parent)
        dialog.title("Завершение работы")
        dialog.geometry("400x300")
        dialog.transient(self.parent)
        dialog.grab_set()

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