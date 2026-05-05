import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

class RandomTaskGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("600x500")
        
        # Default tasks organized by type
        self.default_tasks = {
            "Study": ["Прочитать статью", "Решить 5 задач", "Выучить 10 слов", "Посмотреть лекцию"],
            "Sport": ["Сделать зарядку", "Пробежать 2 км", "Отжаться 20 раз", "Присесть 30 раз"],
            "Work": ["Написать отчёт", "Ответить на письма", "Запланировать встречу", "Проверить задачи"]
        }
        
        self.tasks = {}
        self.history = []
        self.data_file = "tasks.json"
        
        self.load_data()
        self.setup_ui()
    
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.tasks = data.get("tasks", self.default_tasks.copy())
                    self.history = data.get("history", [])
            except:
                self.tasks = self.default_tasks.copy()
                self.history = []
        else:
            self.tasks = self.default_tasks.copy()
            self.history = []
    
    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump({"tasks": self.tasks, "history": self.history}, f, ensure_ascii=False, indent=2)
    
    def setup_ui(self):
        # Filter frame
        filter_frame = ttk.LabelFrame(self.root, text="Фильтр по типу")
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        self.filter_var = tk.StringVar(value="All")
        filters = ["All", "Study", "Sport", "Work"]
        for f in filters:
            ttk.Radiobutton(filter_frame, text=f, variable=self.filter_var, value=f, 
                           command=self.filter_history).pack(side="left", padx=5, pady=5)
        
        # Generate button
        generate_btn = ttk.Button(self.root, text="Сгенерировать задачу", command=self.generate_task)
        generate_btn.pack(pady=10)
        
        # Current task display
        self.current_task_var = tk.StringVar(value="Нажмите кнопку, чтобы получить задачу")
        current_label = ttk.Label(self.root, textvariable=self.current_task_var, font=("Arial", 12), wraplength=550)
        current_label.pack(pady=10)
        
        # Add new task frame
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую задачу")
        add_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(add_frame, text="Задача:").grid(row=0, column=0, padx=5, pady=5)
        self.new_task_entry = ttk.Entry(add_frame, width=30)
        self.new_task_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Тип:").grid(row=0, column=2, padx=5, pady=5)
        self.new_task_type = ttk.Combobox(add_frame, values=["Study", "Sport", "Work"], width=10)
        self.new_task_type.grid(row=0, column=3, padx=5, pady=5)
        self.new_task_type.set("Study")
        
        add_btn = ttk.Button(add_frame, text="Добавить", command=self.add_task)
        add_btn.grid(row=0, column=4, padx=5, pady=5)
        
        # History frame
        history_frame = ttk.LabelFrame(self.root, text="История задач")
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(history_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.history_listbox = tk.Listbox(history_frame, yscrollcommand=scrollbar.set, font=("Arial", 10))
        self.history_listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.history_listbox.yview)
        
        # Clear history button
        clear_btn = ttk.Button(self.root, text="Очистить историю", command=self.clear_history)
        clear_btn.pack(pady=5)
        
        self.update_history_display()
    
    def generate_task(self):
        filter_type = self.filter_var.get()
        
        if filter_type == "All":
            available_tasks = []
            for tasks in self.tasks.values():
                available_tasks.extend(tasks)
        else:
            available_tasks = self.tasks.get(filter_type, [])
        
        if not available_tasks:
            self.current_task_var.set("Нет задач в выбранной категории!")
            return
        
        task = random.choice(available_tasks)
        category = self.get_task_category(task)
        self.current_task_var.set(f"🎯 {task} ({category})")
        
        # Add to history with timestamp
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.history.append(f"[{timestamp}] {task} ({category})")
        self.save_data()
        self.update_history_display()
    
    def get_task_category(self, task):
        for category, tasks in self.tasks.items():
            if task in tasks:
                return category
        return "Unknown"
    
    def add_task(self):
        task = self.new_task_entry.get().strip()
        task_type = self.new_task_type.get()
        
        # Validation
        if not task:
            messagebox.showerror("Ошибка", "Задача не может быть пустой!")
            return
        
        # Check if task already exists in any category
        for tasks in self.tasks.values():
            if task in tasks:
                messagebox.showerror("Ошибка", "Такая задача уже существует!")
                return
        
        if task_type not in self.tasks:
            self.tasks[task_type] = []
        
        self.tasks[task_type].append(task)
        self.save_data()
        self.new_task_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", f"Задача '{task}' добавлена в категорию {task_type}")
    
    def filter_history(self):
        self.update_history_display()
    
    def update_history_display(self):
        self.history_listbox.delete(0, tk.END)
        filter_type = self.filter_var.get()
        
        for entry in self.history:
            if filter_type == "All":
                self.history_listbox.insert(tk.END, entry)
            else:
                if f"({filter_type})" in entry:
                    self.history_listbox.insert(tk.END, entry)
    
    def clear_history(self):
        self.history = []
        self.save_data()
        self.update_history_display()
        self.current_task_var.set("История очищена")

if __name__ == "__main__":
    root = tk.Tk()
    app = RandomTaskGenerator(root)
    root.mainloop()

