import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime
from threading import Thread

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter - Конвертер валют")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # API настройки (бесплатный ключ с exchangerate-api.com)
        self.api_key = "YOUR_API_KEY_HERE"  # Замените на ваш ключ
        self.base_url = f"https://v6.exchangerate-api.com/v6/{self.api_key}/latest/"
        
        # Данные о валютах
        self.currencies = []
        self.exchange_rates = {}
        
        # История конвертаций
        self.history_file = "history.json"
        self.history = self.load_history()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка доступных валют
        self.load_currencies()
        
    def create_widgets(self):
        """Создание всех элементов интерфейса"""
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка сетки
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Конвертер валют", 
                                font=("Arial", 20, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Секция конвертации
        convert_frame = ttk.LabelFrame(main_frame, text="Конвертация", padding="10")
        convert_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        convert_frame.columnconfigure(1, weight=1)
        
        # Из какой валюты
        ttk.Label(convert_frame, text="Из валюты:", font=("Arial", 11)).grid(
            row=0, column=0, sticky=tk.W, pady=5)
        self.from_currency = ttk.Combobox(convert_frame, values=[], state="readonly", width=15)
        self.from_currency.grid(row=0, column=1, sticky=tk.W, pady=5, padx=10)
        self.from_currency.set("USD")
        
        # В какую валюту
        ttk.Label(convert_frame, text="В валюту:", font=("Arial", 11)).grid(
            row=1, column=0, sticky=tk.W, pady=5)
        self.to_currency = ttk.Combobox(convert_frame, values=[], state="readonly", width=15)
        self.to_currency.grid(row=1, column=1, sticky=tk.W, pady=5, padx=10)
        self.to_currency.set("EUR")
        
        # Сумма
        ttk.Label(convert_frame, text="Сумма:", font=("Arial", 11)).grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.amount_entry = ttk.Entry(convert_frame, width=20, font=("Arial", 11))
        self.amount_entry.grid(row=2, column=1, sticky=tk.W, pady=5, padx=10)
        
        # Кнопка конвертации
        self.convert_btn = ttk.Button(convert_frame, text="Конвертировать", 
                                      command=self.convert_currency)
        self.convert_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Результат
        self.result_label = ttk.Label(convert_frame, text="", font=("Arial", 14, "bold"))
        self.result_label.grid(row=4, column=0, columnspan=2, pady=10)
        
        # Секция истории
        history_frame = ttk.LabelFrame(main_frame, text="История конвертаций", padding="10")
        history_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # Таблица истории
        columns = ("Дата", "Сумма", "Из", "В", "Результат")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)
        
        # Настройка колонок
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=120)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопки управления историей
        button_frame = ttk.Frame(history_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Очистить историю", 
                  command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Сохранить историю", 
                  command=self.save_history_to_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Загрузить историю", 
                  command=self.load_history_from_file).pack(side=tk.LEFT, padx=5)
        
        # Загрузка истории в таблицу
        self.update_history_display()
        
    def load_currencies(self):
        """Загрузка списка доступных валют из API"""
        try:
            response = requests.get(f"{self.base_url}USD", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.currencies = list(data['conversion_rates'].keys())
                self.from_currency['values'] = self.currencies
                self.to_currency['values'] = self.currencies
                self.update_status("Валюты загружены успешно")
            else:
                self.use_fallback_currencies()
        except Exception as e:
            self.update_status(f"Ошибка загрузки валют: {str(e)}")
            self.use_fallback_currencies()
            
    def use_fallback_currencies(self):
        """Использование базового списка валют при ошибке API"""
        fallback_currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY", "KZT", "UAH"]
        self.currencies = fallback_currencies
        self.from_currency['values'] = self.currencies
        self.to_currency['values'] = self.currencies
        self.update_status("Используется базовый список валют")
        
    def get_exchange_rate(self, from_curr, to_curr):
        """Получение курса обмена из API"""
        try:
            url = f"{self.base_url}{from_curr}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                rate = data['conversion_rates'].get(to_curr)
                if rate:
                    return rate
                else:
                    raise ValueError(f"Валюта {to_curr} не найдена")
            else:
                raise Exception(f"API ошибка: {response.status_code}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить курс: {str(e)}")
            return None
            
    def validate_amount(self, amount_str):
        """Проверка корректности введенной суммы"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return False
            return True
        except ValueError:
            messagebox.showerror("Ошибка", "Пожалуйста, введите корректное число")
            return False
            
    def convert_currency(self):
        """Основная функция конвертации"""
        amount_str = self.amount_entry.get().strip()
        
        if not self.validate_amount(amount_str):
            return
            
        amount = float(amount_str)
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        
        if from_curr == to_curr:
            result = amount
        else:
            # Показываем индикатор загрузки
            self.convert_btn.config(state="disabled", text="Загрузка...")
            self.root.update()
            
            # Запускаем запрос в отдельном потоке
            thread = Thread(target=self.perform_conversion, 
                          args=(amount, from_curr, to_curr))
            thread.start()
            
    def perform_conversion(self, amount, from_curr, to_curr):
        """Выполнение конвертации (в отдельном потоке)"""
        try:
            rate = self.get_exchange_rate(from_curr, to_curr)
            if rate is None:
                self.root.after(0, lambda: self.convert_btn.config(state="normal", text="Конвертировать"))
                return
                
            result = amount * rate
            
            # Обновление результата в основном потоке
            self.root.after(0, lambda: self.show_result(amount, from_curr, to_curr, result))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Конвертация не удалась: {str(e)}"))
            self.root.after(0, lambda: self.convert_btn.config(state="normal", text="Конвертировать"))
            
    def show_result(self, amount, from_curr, to_curr, result):
        """Отображение результата и сохранение в истории"""
        result_text = f"{amount:.2f} {from_curr} = {result:.2f} {to_curr}"
        self.result_label.config(text=result_text)
        
        # Сохраняем в историю
        history_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "from_currency": from_curr,
            "to_currency": to_curr,
            "result": result
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_display()
        
        self.convert_btn.config(state="normal", text="Конвертировать")
        
    def load_history(self):
        """Загрузка истории из JSON файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
        
    def save_history(self):
        """Сохранение истории в JSON файл"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {str(e)}")
            
    def save_history_to_file(self):
        """Сохранение истории в выбранный файл"""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Успех", f"История сохранена в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")
                
    def load_history_from_file(self):
        """Загрузка истории из выбранного файла"""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
                self.update_history_display()
                self.save_history()  # Сохраняем в основной файл
                messagebox.showinfo("Успех", f"История загружена из {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить: {str(e)}")
                
    def update_history_display(self):
        """Обновление отображения истории"""
        # Очищаем таблицу
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
            
        # Добавляем записи
        for entry in reversed(self.history[-50:]):  # Показываем последние 50 записей
            self.history_tree.insert("", tk.END, values=(
                entry["timestamp"],
                f"{entry['amount']:.2f}",
                entry["from_currency"],
                entry["to_currency"],
                f"{entry['result']:.2f}"
            ))
            
    def clear_history(self):
        """Очистка истории"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_display()
            self.update_status("История очищена")
            
    def update_status(self, message):
        """Обновление статуса в заголовке окна"""
        self.root.title(f"Currency Converter - {message}")

def main():
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()

if __name__ == "__main__":
    main()