import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import CarServiceDB


class MasterPanel:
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

        # Вкладки
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)

        # Создаем вкладки
        self.setup_current_jobs_tab()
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

        # Обновляем список
        self.refresh_current_jobs()

    def refresh_current_jobs(self):
        """Обновление списка текущих работ"""
        for item in self.current_jobs_tree.get_children():
            self.current_jobs_tree.delete(item)

        # Получаем заявки, которые назначены этому мастеру и имеют статус "в работе"
        current_jobs = self.db.get_all_records(status='в работе', master_id=self.current_user['id'])

        for job in current_jobs:
            car_info = f"{job['car_brand']} {job['car_model']}"
            notes = job.get('notes', '')[:50] + '...' if len(job.get('notes', '')) > 50 else job.get('notes', '')

            self.current_jobs_tree.insert('', 'end', values=(
                job['id'], job['date'], job['time'], job['fio'],
                job['phone'], car_info, job['service'], notes
            ))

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
        dialog = tk.Toplevel(self.parent)
        dialog.title("Завершение работы")
        dialog.geometry("400x300")
        dialog.transient(self.parent)
        dialog.grab_set()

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