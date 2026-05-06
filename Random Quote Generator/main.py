import tkinter as tk
from tkinter import messagebox, ttk
import random
import json
import os

# --- 1. Список предопределённых цитат (База данных) ---
QUOTES_DATABASE = [
    {"text": "Жизнь — это то, что происходит, пока ты строишь другие планы.", "author": "Джон Леннон", "theme": "жизнь"},
    {"text": "Будь тем изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди", "theme": "мотивация"},
    {"text": "Единственный способ делать великие дела — любить то, что ты делаешь.", "author": "Стив Джобс", "theme": "успех"},
    {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "theme": "знания"},
    {"text": "Величайшая слава не в том, чтобы никогда не ошибаться, а в том, чтобы уметь подняться каждый раз, когда падаешь.", "author": "Конфуций", "theme": "мудрость"},
]

# --- 2. Пути к файлам ---
HISTORY_FILE = "quotes.json"

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("700x500")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing) # Обработка закрытия окна

        # Данные приложения
        self.history = [] # История сгенерированных цитат
        self.load_history()

        # --- 3. Создание виджетов GUI ---
        self.create_widgets()

    def create_widgets(self):
        # Рамка для генерации цитаты
        frame_quote = tk.LabelFrame(self.root, text="Сгенерировать цитату", padx=10, pady=10)
        frame_quote.pack(padx=10, pady=10, fill="x")

        self.quote_text = tk.Text(frame_quote, height=4, width=60, wrap="word", state="disabled")
        self.quote_text.pack(pady=5)

        self.author_label = tk.Label(frame_quote, text="- Автор", font=('Arial', 10, 'italic'))
        self.author_label.pack(pady=2)

        btn_generate = tk.Button(frame_quote, text="Сгенерировать цитату", command=self.generate_quote)
        btn_generate.pack(pady=10)

        # Рамка для истории и фильтрации
        frame_history = tk.LabelFrame(self.root, text="История и Фильтрация", padx=10, pady=10)
        frame_history.pack(padx=10, pady=10, fill="both", expand=True)

        # Поля фильтрации
        filter_frame = tk.Frame(frame_history)
        filter_frame.pack(fill="x")

        tk.Label(filter_frame, text="Фильтр по автору:").grid(row=0, column=0, sticky="w")
        self.filter_author = tk.Entry(filter_frame)
        self.filter_author.grid(row=1, column=0, sticky="ew")

        tk.Label(filter_frame, text="Фильтр по теме:").grid(row=0, column=1, sticky="w")
        self.filter_theme = tk.Entry(filter_frame)
        self.filter_theme.grid(row=1, column=1, sticky="ew")

        btn_filter = tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        btn_filter.grid(row=1, column=2, padx=5)

        # Список истории (Listbox)
        self.history_listbox = tk.Listbox(frame_history, height=12)
        self.history_listbox.pack(fill="both", expand=True)
        
        # Полоса прокрутки для списка
        scrollbar = ttk.Scrollbar(frame_history, command=self.history_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_listbox.config(yscrollcommand=scrollbar.set)
        
    def generate_quote(self):
        """Выбирает случайную цитату из базы и отображает её."""
        quote = random.choice(QUOTES_DATABASE)
        
        # Отображение цитаты в GUI
        self.quote_text.config(state="normal")
        self.quote_text.delete(1.0, tk.END)
        self.quote_text.insert(tk.END, quote["text"])
        self.quote_text.config(state="disabled")
        
        self.author_label.config(text=f"- {quote['author']} (Тема: {quote['theme']})")
        
        # Добавление в историю и сохранение
        self.add_to_history(quote)
        
    def add_to_history(self, quote):
        """Добавляет цитату в историю и обновляет список."""
        self.history.append(quote)
        
        # Отображаем только последние 10 элементов для удобства интерфейса,
        # но сохраняем всю историю в файл.
        display_history = self.history[-10:]
        
        self.update_history_display(display_history)
        
    def update_history_display(self, history_to_display):
        """Обновляет виджет Listbox данными из истории."""
        self.history_listbox.delete(0, tk.END)
        
        for i, q in enumerate(history_to_display):
            entry = f"{i+1}. \"{q['text']}\" - {q['author']} ({q['theme']})"
            self.history_listbox.insert(tk.END, entry)
            
    def apply_filter(self):
        """Фильтрует историю по автору и/или теме."""
        author = self.filter_author.get().lower()
        theme = self.filter_theme.get().lower()
        
        filtered = []
        
        for q in self.history:
            match_author = author in q["author"].lower()
            match_theme = theme in q["theme"].lower()
            
            if (not author and not theme) or (author and theme and match_author and match_theme) or \
               (author and not theme and match_author) or (not author and theme and match_theme):
                filtered.append(q)
                
        if not filtered:
            messagebox.showinfo("Фильтр", "Совпадений не найдено.")
            
        self.update_history_display(filtered)
    
    def load_history(self):
        """Загружает историю из файла JSON при запуске."""
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.history = data
                        print(f"История загружена. Всего записей: {len(self.history)}")
                    else:
                        print("Файл истории поврежден или имеет неверный формат.")
            except (json.JSONDecodeError, IOError) as e:
                print(f"Ошибка при загрузке истории: {e}")
                self.history = []
    
    def save_history(self):
        """Сохраняет историю в файл JSON при закрытии приложения."""
        try:
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            print("История успешно сохранена.")
            return True
        except IOError as e:
            print(f"Ошибка при сохранении истории: {e}")
            return False

    def on_closing(self):
        """Обработка события закрытия окна приложения."""
        if self.save_history():
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()
