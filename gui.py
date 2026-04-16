# gui.py
import tkinter as tk
from tkinter import messagebox
import webbrowser
import matplotlib.pyplot as plt
from collections import Counter
from urllib.parse import urlparse
import re

from parser import parse_news
from database import (
    init_db, #creates tables in the database if they do not already exist
    get_news_id_by_url, #return news id by its URL
    save_click, #remember click on the news
    get_connection #return conection with SQLite
)


class NewsApp:
    def __init__(self, root):   #__init__ it is a constructor, that colled while we creating object
        self.root = root    # root - main Tkinter window
        self.root.title("Парсер новин")   # window's name

        self.main_menu()  # show main menu when start program

    def main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        label = tk.Label(self.root, text="Оберіть дію:", font=("Arial", 14))
        label.pack(pady=20)

        btn_parse = tk.Button(
            self.root,
            text="Зібрати новини",
            width=30,
            command=self.show_url_input
        )
        btn_parse.pack(pady=10)

        btn_stats = tk.Button(
            self.root,
            text="Переглянути статистику",
            width=30,
            command=self.show_statistics_menu
        )
        btn_stats.pack(pady=10)

    def show_url_input(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        label = tk.Label(self.root, text="Введіть URL сайту новин (Shift + Insert):")
        label.pack(pady=5)

        self.url_entry = tk.Entry(self.root, width=60)
        self.url_entry.pack(pady=5)

        parse_button = tk.Button(
            self.root,
            text="Зібрати новини",
            command=self.start_parsing
        )
        parse_button.pack(pady=10)

        back_button = tk.Button(
            self.root,
            text="← Назад",
            command=self.main_menu
        )
        back_button.pack(pady=5)

    def start_parsing(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Увага", "Введіть URL сайту новин")
            return

        news_list = parse_news(url)

        if not news_list:
            messagebox.showinfo("Результат", "Не знайдено новин")
            return

        self.show_results_window(news_list)

    def show_results_window(self, news_list):
        result_window = tk.Toplevel(self.root)
        result_window.title("Новини за сьогодні")
        result_window.geometry("800x600")

        container = tk.Frame(result_window)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        scrollable_frame = tk.Frame(canvas)
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        for title, link in news_list:
            news_id = get_news_id_by_url(link)

            btn = tk.Button(
                scrollable_frame,
                text=title,
                fg="blue",
                cursor="hand2",
                wraplength=750,
                justify="left",
                anchor="w",
                command=lambda nid=news_id, lnk=link: self.open_news(nid, lnk)
            )
            btn.pack(fill="x", padx=10, pady=5)

    def open_news(self, news_id, url):
        if news_id is not None:
            save_click(news_id)
        webbrowser.open(url)

    # --- НОВЕ МЕНЮ СТАТИСТИКИ ---

    def show_statistics_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        label = tk.Label(self.root, text="Оберіть тип статистики:", font=("Arial", 14))
        label.pack(pady=20)

        btn1 = tk.Button(
            self.root,
            text="Частота використання сайтів",
            width=40,
            command=self.show_site_frequency_chart
        )
        btn1.pack(pady=10)

        btn2 = tk.Button(
            self.root,
            text="Активність по днях",
            width=40,
            command=self.show_daily_activity_chart
        )
        btn2.pack(pady=10)

        btn3 = tk.Button(
            self.root,
            text="Аналіз тем новин",
            width=40,
            command=self.show_topic_analysis
        )
        btn3.pack(pady=10)

        back = tk.Button(
            self.root,
            text="← Назад",
            width=20,
            command=self.main_menu
        )
        back.pack(pady=20)

    #Частота використання сайтів

    def show_site_frequency_chart(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT news.url
            FROM clicks
            JOIN news ON clicks.news_id = news.id
        """)

        urls = [row[0] for row in cur.fetchall()]
        conn.close()

        if not urls:
            messagebox.showinfo("Статистика", "Немає даних для аналізу.")
            return

        domains = [urlparse(u).netloc.replace("www.", "") for u in urls]
        counts = Counter(domains)

        labels = list(counts.keys())
        values = list(counts.values())

        plt.figure(figsize=(7, 7))
        plt.title("Частота використання сайтів (%)")
        plt.pie(values, labels=labels, autopct="%1.1f%%")
        plt.show()

    #Активність по днях

    def show_daily_activity_chart(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT click_time FROM clicks")
        times = [row[0][:10] for row in cur.fetchall()]  # YYYY-MM-DD
        conn.close()

        if not times:
            messagebox.showinfo("Статистика", "Немає даних для аналізу.")
            return

        counts = Counter(times)

        dates = sorted(counts.keys())
        values = [counts[d] for d in dates]

        plt.figure(figsize=(10, 5))
        plt.plot(dates, values, marker="o")
        plt.title("Активність по днях")
        plt.xlabel("Дата")
        plt.ylabel("Кількість переглядів")
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    #Аналіз тем новин

    def show_topic_analysis(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT title FROM news")
        titles = [row[0] for row in cur.fetchall()]
        conn.close()

        if not titles:
            messagebox.showinfo("Статистика", "Немає даних для аналізу.")
            return

        text = " ".join(titles).lower()

        words = re.findall(r"[a-zA-Zа-яА-ЯіІїЇєЄ']+", text)

        stop_words = {
            "that", "with", "over", "after", "have", "from", "said", "the", "and", "to", "a", "of", "in", "on", "for", "is", "are", "was", "were",
            "що", "як", "це", "та", "але", "від", "про", "за", "у", "в", "до", "і", "не"
        }

        filtered = [w for w in words if w not in stop_words and len(w) > 3]

        counts = Counter(filtered).most_common(20)

        if not counts:
            messagebox.showinfo("Статистика", "Недостатньо даних для аналізу тем.")
            return

        topics = "\n".join([f"{word}: {count}" for word, count in counts])

        messagebox.showinfo("Популярні теми", topics)


def run_app():
    init_db()
    root = tk.Tk()
    app = NewsApp(root)
    root.mainloop()