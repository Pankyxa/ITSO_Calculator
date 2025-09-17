import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import math
import json
import os
import datetime
from itso_calculator import ITSOCalculator


class ITSOCalculatorApp:
    """
    Класс для создания графического интерфейса калькулятора ИТСО
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор численности техников (механиков) ИТСО")
        self.root.geometry("1000x700")

        # Установка обработчика закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Создание экземпляра калькулятора
        self.calculator = ITSOCalculator()

        # Инициализация переменных
        self.initialize_variables()

        # Загрузка настроек
        self.load_settings()

        # Создание вкладок
        self.create_tabs()

        # Автоматическая загрузка сохраненных настроек
        self.load_settings()

        # Добавление обработчика закрытия окна для автосохранения настроек
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Настройка автосохранения при изменении данных
        self.setup_auto_save()

        # Настройка периодического автосохранения (каждые 5 минут)
        self.setup_periodic_save()

    def initialize_variables(self):
        """Инициализация переменных интерфейса"""
        # Основной расчет
        self.total_labor_var = tk.StringVar(value="1000")
        self.effective_fund_var = tk.StringVar(value="1700")
        self.result_var = tk.StringVar(value="")

        # Расчет трудозатрат
        self.itso_name_var = tk.StringVar()
        self.cold_days_var = tk.StringVar(value="90")
        self.warm_days_var = tk.StringVar(value="60")
        self.norm_labor_var = tk.StringVar(value="100")
        self.distance_var = tk.StringVar(value="150")
        self.cold_coef_var = tk.StringVar(value="1.2")
        self.warm_coef_var = tk.StringVar(value="1.1")
        self.production_coef_var = tk.StringVar(value="1.0")
        self.total_labor_result_var = tk.StringVar(value="0")

        # Фонд рабочего времени
        self.days_in_year_var = tk.StringVar(value="365")
        self.days_off_var = tk.StringVar(value="104")
        self.work_hours_var = tk.StringVar(value="8")
        self.combat_training_var = tk.StringVar(value="120")
        self.daily_activities_var = tk.StringVar(value="80")
        self.special_duties_var = tk.StringVar(value="160")
        self.vacation_var = tk.StringVar(value="240")
        self.work_norm_result_var = tk.StringVar(value="0")
        self.non_productive_result_var = tk.StringVar(value="0")
        self.effective_fund_result_var = tk.StringVar(value="0")

        # Коэффициенты
        self.equipment_coef_var = tk.StringVar(value="1.0")
        self.electrical_coef_var = tk.StringVar(value="1.0")
        self.commissioning_coef_var = tk.StringVar(value="1.0")
        self.electrostatic_coef_var = tk.StringVar(value="1.0")
        self.explosion_coef_var = tk.StringVar(value="1.0")
        self.height_coef_var = tk.StringVar(value="1.0")
        self.confined_coef_var = tk.StringVar(value="1.0")
        self.special_suit_coef_var = tk.StringVar(value="1.0")
        self.production_coef_result_var = tk.StringVar(value="1.0")

        # Статус
        self.status_var = tk.StringVar(value="Готово")

    def create_tabs(self):
        """Создание вкладок интерфейса"""
        self.tab_control = ttk.Notebook(self.root)

        # Вкладка основного расчета
        self.main_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.main_tab, text="Основной расчет")
        self.setup_main_tab()

        # Вкладка расчета трудозатрат
        self.labor_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.labor_tab, text="Расчет трудозатрат")
        self.setup_labor_tab()

        # Вкладка расчета фонда рабочего времени
        self.time_fund_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.time_fund_tab, text="Фонд рабочего времени")
        self.setup_time_fund_tab()

        # Вкладка коэффициентов
        self.coefficients_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.coefficients_tab, text="Коэффициенты")
        self.setup_coefficients_tab()

        # Вкладка справки
        self.help_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.help_tab, text="Справка")
        self.setup_help_tab()

        self.tab_control.pack(expand=1, fill="both")

        # Добавление строки состояния
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")

    def setup_main_tab(self):
        """Настройка вкладки основного расчета"""
        main_frame = ttk.Frame(self.main_tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовок
        title_label = ttk.Label(main_frame,
                                text="Расчет численности техников (механиков) по техническому обслуживанию ИТСО",
                                font=("Arial", 12, "bold"))
        title_label.pack(pady=10)

        # Описание формулы
        formula_label = ttk.Label(main_frame,
                                  text="Формула расчета: C = Tобщ / Fд\n"
                                       "где:\nC - численность техников (механиков)\n"
                                       "Tобщ - годовые трудозатраты на техническое обслуживание всех ИТСО\n"
                                       "Fд - действительный фонд рабочего времени одного специалиста")
        formula_label.pack(pady=10)

        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(main_frame, text="Исходные данные")
        input_frame.pack(fill="both", padx=10, pady=10)

        # Годовые трудозатраты
        ttk.Label(input_frame, text="Годовые трудозатраты на техническое обслуживание всех ИТСО (Tобщ), часов:").grid(
            row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.total_labor_var, width=15).grid(row=0, column=1, padx=5, pady=5)

        # Кнопка для расчета трудозатрат
        ttk.Button(input_frame, text="Рассчитать трудозатраты",
                   command=self.open_labor_calculation).grid(row=0, column=2, padx=5, pady=5)

        # Действительный фонд рабочего времени
        ttk.Label(input_frame, text="Действительный фонд рабочего времени (Fд), часов:").grid(row=1, column=0,
                                                                                              sticky="w", padx=5,
                                                                                              pady=5)
        ttk.Entry(input_frame, textvariable=self.effective_fund_var, width=15).grid(row=1, column=1, padx=5, pady=5)

        # Кнопка для расчета фонда рабочего времени
        ttk.Button(input_frame, text="Рассчитать фонд времени",
                   command=self.open_time_fund_calculation).grid(row=1, column=2, padx=5, pady=5)

        # Кнопка расчета
        ttk.Button(main_frame, text="Рассчитать численность техников",
                   command=self.calculate_staff).pack(pady=10)

        # Результат
        result_frame = ttk.LabelFrame(main_frame, text="Результат расчета")
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)

        result_label = ttk.Label(result_frame, textvariable=self.result_var, font=("Arial", 12, "bold"))
        result_label.pack(pady=10)

        # Пояснение к результату
        self.explanation_text = scrolledtext.ScrolledText(result_frame, width=80, height=8)
        self.explanation_text.pack(pady=10, fill="both", expand=True)

    def open_labor_calculation(self):
        """Открытие вкладки расчета трудозатрат"""
        self.tab_control.select(self.labor_tab)

    def open_time_fund_calculation(self):
        """Открытие вкладки расчета фонда рабочего времени"""
        self.tab_control.select(self.time_fund_tab)

    def open_coefficients_calculation(self):
        """Открытие вкладки расчета коэффициентов"""
        self.tab_control.select(self.coefficients_tab)

    def update_total_labor(self):
        """Обновление суммарных трудозатрат"""
        total_labor = 0
        for item in self.itso_table.get_children():
            values = self.itso_table.item(item, "values")
            total_labor += float(values[2])

        self.total_labor_result_var.set(f"{total_labor:.2f}")

    def add_itso(self):
        """Добавление ИТСО в список"""
        try:
            name = self.itso_name_var.get()
            if not name:
                messagebox.showerror("Ошибка", "Введите наименование ИТСО")
                return

            # Получение параметров
            cold_days = int(self.cold_days_var.get())
            warm_days = int(self.warm_days_var.get())
            norm_labor = float(self.norm_labor_var.get())
            distance = float(self.distance_var.get())
            cold_coef = float(self.cold_coef_var.get())
            warm_coef = float(self.warm_coef_var.get())
            production_coef = float(self.production_coef_var.get())

            # Расчет долей дней
            days_in_year = 365
            cold_days_ratio = self.calculator.calculate_days_ratio(cold_days, days_in_year)
            warm_days_ratio = self.calculator.calculate_days_ratio(warm_days, days_in_year)
            normal_days_ratio = self.calculator.calculate_normal_days_ratio(cold_days_ratio, warm_days_ratio)

            # Расчет времени перехода
            transition_time = self.calculator.calculate_transition_time(distance)

            # Расчет базовых трудозатрат
            base_labor = self.calculator.calculate_base_labor(norm_labor, transition_time, production_coef)

            # Расчет трудозатрат по периодам
            cold_days_labor = self.calculator.calculate_cold_days_labor(cold_days_ratio, base_labor, cold_coef)
            warm_days_labor = self.calculator.calculate_warm_days_labor(warm_days_ratio, base_labor, warm_coef)
            normal_days_labor = self.calculator.calculate_normal_days_labor(normal_days_ratio, base_labor)

            # Расчет общих трудозатрат на единицу ИТСО
            unit_labor = self.calculator.calculate_unit_labor_hours(cold_days_labor, warm_days_labor, normal_days_labor)

            # Добавление в таблицу
            item_count = len(self.itso_table.get_children()) + 1
            self.itso_table.insert("", "end", values=(item_count, name, f"{unit_labor:.2f}"))

            # Обновление суммарных трудозатрат
            self.update_total_labor()

            # Автосохранение после добавления ИТСО
            self.auto_save()

            # Очистка поля наименования
            self.itso_name_var.set("")

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def remove_itso(self):
        """Удаление выбранного ИТСО из списка"""
        selected_item = self.itso_table.selection()
        if not selected_item:
            messagebox.showinfo("Информация", "Выберите ИТСО для удаления")
            return

        self.itso_table.delete(selected_item)

        # Обновление нумерации
        items = self.itso_table.get_children()
        for i, item in enumerate(items, 1):
            values = self.itso_table.item(item, "values")
            self.itso_table.item(item, values=(i, values[1], values[2]))

        # Обновление суммарных трудозатрат
        self.update_total_labor()

        # Автосохранение после удаления ИТСО
        self.auto_save()

    def clear_itso_list(self):
        """Очистка списка ИТСО"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить весь список ИТСО?"):
            for item in self.itso_table.get_children():
                self.itso_table.delete(item)
            self.update_total_labor()

            # Автосохранение после очистки списка
            self.auto_save()

    def transfer_labor_to_main(self):
        """Перенос результата расчета трудозатрат в основной расчет"""
        self.total_labor_var.set(self.total_labor_result_var.get())
        self.tab_control.select(self.main_tab)
        messagebox.showinfo("Информация", "Значение трудозатрат перенесено в основной расчет")

        # Автосохранение после переноса
        self.auto_save()

    def setup_labor_tab(self):
        """Настройка вкладки расчета трудозатрат"""
        labor_frame = ttk.LabelFrame(self.labor_tab, text="Расчет годовых трудозатрат на техническое обслуживание")
        labor_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Описание формулы
        formula_label = ttk.Label(labor_frame,
                                  text="Формула расчета: Tобщ = T1 + T2 + T3 + ... + Ti\n"
                                       "где:\nTi - годовые трудозатраты на техническое обслуживание одной единицы ИТСО")
        formula_label.pack(pady=10)

        # Фрейм для списка ИТСО
        itso_list_frame = ttk.LabelFrame(labor_frame, text="Список ИТСО")
        itso_list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Таблица ИТСО
        columns = ("№", "Наименование", "Трудозатраты (часов)")
        self.itso_table = ttk.Treeview(itso_list_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.itso_table.heading(col, text=col)
            if col == "Наименование":
                self.itso_table.column(col, width=300)
            else:
                self.itso_table.column(col, width=100, anchor="center")

        self.itso_table.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(itso_list_frame, orient="vertical", command=self.itso_table.yview)
        scrollbar.pack(side="right", fill="y")
        self.itso_table.configure(yscrollcommand=scrollbar.set)

        # Фрейм для добавления ИТСО
        add_itso_frame = ttk.LabelFrame(labor_frame, text="Добавить ИТСО")
        add_itso_frame.pack(fill="both", padx=10, pady=10)

        # Наименование ИТСО
        ttk.Label(add_itso_frame, text="Наименование ИТСО:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(add_itso_frame, textvariable=self.itso_name_var, width=40).grid(row=0, column=1, padx=5, pady=5)

        # Фрейм для расчета трудозатрат одного ИТСО
        unit_labor_frame = ttk.LabelFrame(add_itso_frame,
                                          text="Расчет трудозатрат одной единицы ИТСО (Ti = Tхд + Tтд + Tнку)")
        unit_labor_frame.grid(row=1, column=0, columnspan=2, sticky="we", padx=5, pady=5)

        # Холодные дни
        ttk.Label(unit_labor_frame, text="Количество холодных дней в году (n):").grid(row=0, column=0, sticky="w",
                                                                                      padx=5, pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.cold_days_var, width=10).grid(row=0, column=1, padx=5, pady=5)

        # Теплые дни
        ttk.Label(unit_labor_frame, text="Количество теплых дней в году (m):").grid(row=1, column=0, sticky="w", padx=5,
                                                                                    pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.warm_days_var, width=10).grid(row=1, column=1, padx=5, pady=5)

        # Базовые трудозатраты
        ttk.Label(unit_labor_frame, text="Нормы годовых трудозатрат (Tг), часов:").grid(row=2, column=0, sticky="w",
                                                                                        padx=5, pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.norm_labor_var, width=10).grid(row=2, column=1, padx=5, pady=5)

        # Расстояние
        ttk.Label(unit_labor_frame, text="Расстояние до ИТСО (S), метров:").grid(row=3, column=0, sticky="w", padx=5,
                                                                                 pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.distance_var, width=10).grid(row=3, column=1, padx=5, pady=5)

        # Коэффициенты
        ttk.Label(unit_labor_frame, text="Коэффициент холодных дней (Kх):").grid(row=0, column=2, sticky="w", padx=5,
                                                                                 pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.cold_coef_var, width=10).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(unit_labor_frame, text="Коэффициент теплых дней (Kт):").grid(row=1, column=2, sticky="w", padx=5,
                                                                               pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.warm_coef_var, width=10).grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(unit_labor_frame, text="Общий коэффициент условий (Kу):").grid(row=2, column=2, sticky="w", padx=5,
                                                                                 pady=5)
        ttk.Entry(unit_labor_frame, textvariable=self.production_coef_var, width=10).grid(row=2, column=3, padx=5,
                                                                                          pady=5)

        # Кнопка для расчета коэффициента условий
        ttk.Button(unit_labor_frame, text="Рассчитать Kу",
                   command=self.open_coefficients_calculation).grid(row=2, column=4, padx=5, pady=5)

        # Кнопки управления
        button_frame = ttk.Frame(add_itso_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="Рассчитать и добавить ИТСО",
                   command=self.add_itso).pack(side="left", padx=5)

        ttk.Button(button_frame, text="Удалить выбранное ИТСО",
                   command=self.remove_itso).pack(side="left", padx=5)

        ttk.Button(button_frame, text="Очистить список",
                   command=self.clear_itso_list).pack(side="left", padx=5)

        # Итоговые трудозатраты
        result_frame = ttk.LabelFrame(labor_frame, text="Итоговые трудозатраты")
        result_frame.pack(fill="both", padx=10, pady=10)

        ttk.Label(result_frame, text="Суммарные годовые трудозатраты (Tобщ), часов:").grid(row=0, column=0, sticky="w",
                                                                                           padx=5, pady=5)
        ttk.Label(result_frame, textvariable=self.total_labor_result_var, font=("Arial", 12, "bold")).grid(row=0,
                                                                                                           column=1,
                                                                                                           padx=5,
                                                                                                           pady=5)

        ttk.Button(result_frame, text="Перенести в основной расчет",
                   command=self.transfer_labor_to_main).grid(row=0, column=2, padx=5, pady=5)

    def calculate_work_norm(self):
        """Расчет годовой нормы рабочего времени"""
        try:
            days_in_year = int(self.days_in_year_var.get())
            days_off = int(self.days_off_var.get())
            work_hours = float(self.work_hours_var.get())

            if days_in_year <= 0 or days_off < 0 or work_hours <= 0:
                messagebox.showerror("Ошибка", "Введите корректные значения")
                return

            work_norm = self.calculator.calculate_work_time_norm(days_in_year, days_off, work_hours)
            self.work_norm_result_var.set(f"{work_norm:.2f}")

            # Автосохранение после расчета
            self.auto_save()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def calculate_non_productive(self):
        """Расчет непроизводственных затрат рабочего времени"""
        try:
            combat_training = float(self.combat_training_var.get())
            daily_activities = float(self.daily_activities_var.get())
            special_duties = float(self.special_duties_var.get())
            vacation = float(self.vacation_var.get())

            if combat_training < 0 or daily_activities < 0 or special_duties < 0 or vacation < 0:
                messagebox.showerror("Ошибка", "Значения не могут быть отрицательными")
                return

            non_productive = self.calculator.calculate_non_productive_time(
                combat_training, daily_activities, special_duties, vacation)
            self.non_productive_result_var.set(f"{non_productive:.2f}")

            # Автосохранение после расчета
            self.auto_save()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def calculate_effective_fund(self):
        """Расчет действительного фонда рабочего времени"""
        try:
            if not self.work_norm_result_var.get() or not self.non_productive_result_var.get():
                messagebox.showinfo("Информация",
                                    "Сначала рассчитайте годовую норму рабочего времени и непроизводственные затраты")
                return

            work_norm = float(self.work_norm_result_var.get())
            non_productive = float(self.non_productive_result_var.get())

            if work_norm <= 0:
                messagebox.showerror("Ошибка", "Годовая норма рабочего времени должна быть больше нуля")
                return

            effective_fund = self.calculator.calculate_effective_fund(work_norm, non_productive)

            # Если получилось отрицательное значение, выдаем предупреждение
            if effective_fund <= 0:
                messagebox.showwarning("Предупреждение",
                                       "Непроизводственные затраты превышают годовую норму рабочего времени. "
                                       "Проверьте введенные данные.")
                effective_fund = 1  # Минимальное значение

            self.effective_fund_result_var.set(f"{effective_fund:.2f}")

            # Автосохранение после расчета
            self.auto_save()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def transfer_fund_to_main(self):
        """Перенос результата расчета фонда в основной расчет"""
        if not self.effective_fund_result_var.get():
            messagebox.showinfo("Информация", "Сначала рассчитайте действительный фонд рабочего времени")
            return

        self.effective_fund_var.set(self.effective_fund_result_var.get())
        self.tab_control.select(self.main_tab)
        messagebox.showinfo("Информация", "Значение фонда рабочего времени перенесено в основной расчет")

        # Автосохранение после переноса
        self.auto_save()

    def setup_time_fund_tab(self):
        """Настройка вкладки расчета фонда рабочего времени"""
        time_fund_frame = ttk.LabelFrame(self.time_fund_tab, text="Расчет действительного фонда рабочего времени")
        time_fund_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Описание формулы
        formula_label = ttk.Label(time_fund_frame,
                                  text="Формула расчета: Fд = Fрв - Fнп\n"
                                       "где:\nFд - действительный фонд рабочего времени\n"
                                       "Fрв - годовая норма рабочего времени\n"
                                       "Fнп - годовые непроизводственные затраты рабочего времени")
        formula_label.pack(pady=10)

        # Фрейм для расчета годовой нормы рабочего времени
        work_norm_frame = ttk.LabelFrame(time_fund_frame, text="Годовая норма рабочего времени (Fрв = (d - b) * Vр)")
        work_norm_frame.pack(fill="both", padx=10, pady=10)

        ttk.Label(work_norm_frame, text="Количество дней в году (d):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(work_norm_frame, textvariable=self.days_in_year_var, width=10).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(work_norm_frame, text="Количество выходных дней (b):").grid(row=1, column=0, sticky="w", padx=5,
                                                                              pady=5)
        ttk.Entry(work_norm_frame, textvariable=self.days_off_var, width=10).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(work_norm_frame, text="Продолжительность рабочего дня (Vр), часов:").grid(row=2, column=0, sticky="w",
                                                                                            padx=5, pady=5)
        ttk.Entry(work_norm_frame, textvariable=self.work_hours_var, width=10).grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(work_norm_frame, text="Рассчитать норму рабочего времени",
                   command=self.calculate_work_norm).grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Label(work_norm_frame, text="Годовая норма рабочего времени (Fрв), часов:").grid(row=4, column=0,
                                                                                             sticky="w", padx=5, pady=5)
        ttk.Label(work_norm_frame, textvariable=self.work_norm_result_var, font=("Arial", 12, "bold")).grid(row=4,
                                                                                                            column=1,
                                                                                                            padx=5,
                                                                                                            pady=5)

        # Фрейм для расчета непроизводственных затрат
        non_productive_frame = ttk.LabelFrame(time_fund_frame,
                                              text="Непроизводственные затраты (Fнп = Fбп + Fрд + Fсо + Fот)")
        non_productive_frame.pack(fill="both", padx=10, pady=10)

        ttk.Label(non_productive_frame, text="Затраты на боевую подготовку (Fбп), часов:").grid(row=0, column=0,
                                                                                                sticky="w", padx=5,
                                                                                                pady=5)
        ttk.Entry(non_productive_frame, textvariable=self.combat_training_var, width=10).grid(row=0, column=1, padx=5,
                                                                                              pady=5)

        ttk.Label(non_productive_frame, text="Затраты на мероприятия по распорядку дня (Fрд), часов:").grid(row=1,
                                                                                                            column=0,
                                                                                                            sticky="w",
                                                                                                            padx=5,
                                                                                                            pady=5)
        ttk.Entry(non_productive_frame, textvariable=self.daily_activities_var, width=10).grid(row=1, column=1, padx=5,
                                                                                               pady=5)

        ttk.Label(non_productive_frame, text="Затраты на специальные обязанности (Fсо), часов:").grid(row=2, column=0,
                                                                                                      sticky="w",
                                                                                                      padx=5, pady=5)
        ttk.Entry(non_productive_frame, textvariable=self.special_duties_var, width=10).grid(row=2, column=1, padx=5,
                                                                                             pady=5)

        ttk.Label(non_productive_frame, text="Затраты на отпуск (Fот), часов:").grid(row=3, column=0, sticky="w",
                                                                                     padx=5, pady=5)
        ttk.Entry(non_productive_frame, textvariable=self.vacation_var, width=10).grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(non_productive_frame, text="Рассчитать непроизводственные затраты",
                   command=self.calculate_non_productive).grid(row=4, column=0, columnspan=2, pady=10)

        ttk.Label(non_productive_frame, text="Непроизводственные затраты (Fнп), часов:").grid(row=5, column=0,
                                                                                              sticky="w", padx=5,
                                                                                              pady=5)
        ttk.Label(non_productive_frame, textvariable=self.non_productive_result_var, font=("Arial", 12, "bold")).grid(
            row=5, column=1, padx=5, pady=5)

        # Результат расчета действительного фонда
        result_frame = ttk.LabelFrame(time_fund_frame, text="Результат расчета")
        result_frame.pack(fill="both", padx=10, pady=10)

        ttk.Button(result_frame, text="Рассчитать действительный фонд рабочего времени",
                   command=self.calculate_effective_fund).grid(row=0, column=0, pady=10)

        ttk.Label(result_frame, text="Действительный фонд рабочего времени (Fд), часов:").grid(row=1, column=0,
                                                                                               sticky="w", padx=5,
                                                                                               pady=5)
        ttk.Label(result_frame, textvariable=self.effective_fund_result_var, font=("Arial", 12, "bold")).grid(row=1,
                                                                                                              column=1,
                                                                                                              padx=5,
                                                                                                              pady=5)

        ttk.Button(result_frame, text="Перенести в основной расчет",
                   command=self.transfer_fund_to_main).grid(row=2, column=0, columnspan=2, pady=10)

    def calculate_production_coefficient(self):
        """Расчет общего коэффициента условий производства работ"""
        try:
            equipment_coef = float(self.equipment_coef_var.get())
            electrical_coef = float(self.electrical_coef_var.get())
            commissioning_coef = float(self.commissioning_coef_var.get())
            electrostatic_coef = float(self.electrostatic_coef_var.get())
            explosion_coef = float(self.explosion_coef_var.get())
            height_coef = float(self.height_coef_var.get())
            confined_coef = float(self.confined_coef_var.get())
            special_suit_coef = float(self.special_suit_coef_var.get())

            if (equipment_coef <= 0 or electrical_coef <= 0 or commissioning_coef <= 0 or
                    electrostatic_coef <= 0 or explosion_coef <= 0 or height_coef <= 0 or
                    confined_coef <= 0 or special_suit_coef <= 0):
                messagebox.showerror("Ошибка", "Коэффициенты должны быть положительными числами")
                return

            production_coef = self.calculator.calculate_production_coefficient(
                equipment_coef, electrical_coef, commissioning_coef, electrostatic_coef,
                explosion_coef, height_coef, confined_coef, special_suit_coef)

            self.production_coef_result_var.set(f"{production_coef:.4f}")

            # Автосохранение после расчета
            self.auto_save()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def transfer_coef_to_labor(self):
        """Перенос результата расчета коэффициента в расчет трудозатрат"""
        if not self.production_coef_result_var.get():
            messagebox.showinfo("Информация", "Сначала рассчитайте общий коэффициент условий производства работ")
            return

        self.production_coef_var.set(self.production_coef_result_var.get())
        self.tab_control.select(self.labor_tab)
        messagebox.showinfo("Информация", "Значение коэффициента перенесено в расчет трудозатрат")

        # Автосохранение после переноса
        self.auto_save()

    def setup_coefficients_tab(self):
        """Настройка вкладки коэффициентов"""
        coef_frame = ttk.LabelFrame(self.coefficients_tab, text="Расчет общего коэффициента условий производства работ")
        coef_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Описание формулы
        formula_label = ttk.Label(coef_frame,
                                  text="Формула расчета: Kу = Kпр * Kсовр * Kэ * Kсм * Kвзр * Kв * Kст * Kсп\n"
                                       "где каждый коэффициент учитывает особые условия выполнения работ")
        formula_label.pack(pady=10)

        # Фрейм для ввода коэффициентов
        input_frame = ttk.Frame(coef_frame)
        input_frame.pack(fill="both", padx=10, pady=10)

        # Первый столбец коэффициентов
        ttk.Label(input_frame, text="Kпр - наличие действующего оборудования:").grid(row=0, column=0, sticky="w",
                                                                                     padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.equipment_coef_var, width=10).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Kэ - работы на электроустановках под напряжением:").grid(row=1, column=0,
                                                                                              sticky="w", padx=5,
                                                                                              pady=5)
        ttk.Entry(input_frame, textvariable=self.electrical_coef_var, width=10).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Kсовр - совмещение пусконаладочных работ:").grid(row=2, column=0, sticky="w",
                                                                                      padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.commissioning_coef_var, width=10).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Kсм - защита от электростатических полей:").grid(row=3, column=0, sticky="w",
                                                                                      padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.electrostatic_coef_var, width=10).grid(row=3, column=1, padx=5, pady=5)

        # Второй столбец коэффициентов
        ttk.Label(input_frame, text="Kвзр - работы на взрывоопасном оборудовании:").grid(row=0, column=2, sticky="w",
                                                                                         padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.explosion_coef_var, width=10).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Kв - работы на высоте:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.height_coef_var, width=10).grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Kст - работы в стесненных условиях:").grid(row=2, column=2, sticky="w", padx=5,
                                                                                pady=5)
        ttk.Entry(input_frame, textvariable=self.confined_coef_var, width=10).grid(row=2, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Kсп - работы в противогазе или спецкостюме:").grid(row=3, column=2, sticky="w",
                                                                                        padx=5, pady=5)
        ttk.Entry(input_frame, textvariable=self.special_suit_coef_var, width=10).grid(row=3, column=3, padx=5, pady=5)

        # Кнопка расчета
        ttk.Button(coef_frame, text="Рассчитать общий коэффициент",
                   command=self.calculate_production_coefficient).pack(pady=10)

        # Результат
        result_frame = ttk.LabelFrame(coef_frame, text="Результат расчета")
        result_frame.pack(fill="both", padx=10, pady=10)

        ttk.Label(result_frame, text="Общий коэффициент условий производства работ (Kу):").grid(row=0, column=0,
                                                                                                sticky="w", padx=5,
                                                                                                pady=5)
        ttk.Label(result_frame, textvariable=self.production_coef_result_var, font=("Arial", 12, "bold")).grid(row=0,
                                                                                                               column=1,
                                                                                                               padx=5,
                                                                                                               pady=5)

        ttk.Button(result_frame, text="Перенести в расчет трудозатрат",
                   command=self.transfer_coef_to_labor).grid(row=1, column=0, columnspan=2, pady=10)

        # Пояснения к коэффициентам
        explanation_frame = ttk.LabelFrame(coef_frame, text="Пояснения к коэффициентам")
        explanation_frame.pack(fill="both", expand=True, padx=10, pady=10)

        explanation_text = scrolledtext.ScrolledText(explanation_frame, width=80, height=10)
        explanation_text.pack(pady=10, fill="both", expand=True)

        explanation_text.insert(tk.END, """
Kпр - коэффициент, учитывающий наличие в зоне производства работ действующего оборудования или движения транспорта.

Kэ - коэффициент, учитывающий выполнение работ на действующих электроустановках, находящихся под напряжением.

Kсовр - коэффициент, учитывающий совмещение пусконаладочных и строительно-монтажных работ.

Kсм - коэффициент, учитывающий необходимость защиты от электростатических и электромагнитных полей.

Kвзр - коэффициент, учитывающий выполнение работ на оборудовании во взрывоопасном исполнении.

Kв - коэффициент, учитывающий выполнение работ на высоте.

Kст - коэффициент, учитывающий выполнение работ в стесненных условиях.

Kсп - коэффициент, учитывающий выполнение работ в противогазе или специальном костюме.
""")
        explanation_text.config(state="disabled")  # Запрет редактирования

    def setup_help_tab(self):
        """Настройка вкладки справки"""
        help_frame = ttk.Frame(self.help_tab)
        help_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовок
        title_label = ttk.Label(help_frame,
                                text="Справка по использованию калькулятора",
                                font=("Arial", 12, "bold"))
        title_label.pack(pady=10)

        # Текст справки
        help_text = scrolledtext.ScrolledText(help_frame, width=80, height=25)
        help_text.pack(pady=10, fill="both", expand=True)

        help_text.insert(tk.END, """
РУКОВОДСТВО ПО ИСПОЛЬЗОВАНИЮ КАЛЬКУЛЯТОРА ЧИСЛЕННОСТИ ТЕХНИКОВ ИТСО

1. ОБЩИЕ СВЕДЕНИЯ
----------------
Данный калькулятор предназначен для расчета численности техников (механиков) по техническому обслуживанию инженерно-технических средств охраны (ИТСО).

Основная формула расчета: C = Tобщ / Fд
где:
- C - численность техников (механиков)
- Tобщ - годовые трудозатраты на техническое обслуживание всех ИТСО
- Fд - действительный фонд рабочего времени одного специалиста

2. ПОРЯДОК РАБОТЫ С КАЛЬКУЛЯТОРОМ
--------------------------------
2.1. Вкладка "Основной расчет"
    - Введите значения годовых трудозатрат и действительного фонда рабочего времени
    - Нажмите кнопку "Рассчитать численность техников"
    - Результат отобразится в поле "Результат расчета"

2.2. Вкладка "Расчет трудозатрат"
    - Добавьте все ИТСО, для которых требуется рассчитать трудозатраты
    - Для каждого ИТСО укажите:
        * Наименование ИТСО
        * Количество холодных и теплых дней в году
        * Нормы годовых трудозатрат
        * Расстояние до ИТСО
        * Коэффициенты холодных и теплых дней
        * Общий коэффициент условий производства работ
    - После добавления всех ИТСО, перенесите результат в основной расчет

2.3. Вкладка "Фонд рабочего времени"
    - Рассчитайте годовую норму рабочего времени
    - Рассчитайте непроизводственные затраты рабочего времени
    - Рассчитайте действительный фонд рабочего времени
    - Перенесите результат в основной расчет

2.4. Вкладка "Коэффициенты"
    - Введите значения коэффициентов условий производства работ
    - Рассчитайте общий коэффициент
    - Перенесите результат в расчет трудозатрат

3. ФОРМУЛЫ РАСЧЕТА
----------------
3.1. Расчет трудозатрат на единицу ИТСО:
    Ti = Tхд + Tтд + Tнку
    где:
    - Tхд = Dхд * Tб * Kх - трудозатраты в период холодных дней
    - Tтд = Dтд * Tб * Kт - трудозатраты в период теплых дней
    - Tнку = Dнку * Tб - трудозатраты в период нормальных климатических условий
    - Tб = (Tг + tп) * Kу - базовые трудозатраты
    - tп = 2 * S / V - время перехода к ИТСО
    - Dхд = n/d - доля холодных дней в году
    - Dтд = m/d - доля теплых дней в году
    - Dнку = 1 - Dхд - Dтд - доля дней с нормальными климатическими условиями

3.2. Расчет годовой нормы рабочего времени:
    Fрв = (d - b) * Vр
    где:
    - d - количество дней в году
    - b - количество выходных дней
    - Vр - продолжительность рабочего дня

3.3. Расчет непроизводственных затрат:
    Fнп = Fбп + Fрд + Fсо + Fот
    где:
    - Fбп - затраты на боевую подготовку
    - Fрд - затраты на мероприятия по распорядку дня
    - Fсо - затраты на специальные обязанности
    - Fот - затраты на отпуск

3.4. Расчет действительного фонда рабочего времени:
    Fд = Fрв - Fнп

3.5. Расчет общего коэффициента условий производства работ:
    Kу = Kпр * Kсовр * Kэ * Kсм * Kвзр * Kв * Kст * Kсп

4. СОХРАНЕНИЕ И ЗАГРУЗКА ДАННЫХ
-----------------------------
Все введенные данные автоматически сохраняются при закрытии программы и загружаются при ее запуске.
""")
        help_text.config(state="disabled")  # Запрет редактирования

        # Информация о версии
        version_label = ttk.Label(help_frame, text="Версия 1.0")
        version_label.pack(side="right", padx=10, pady=10)

    def calculate_staff(self):
        """Расчет численности техников"""
        try:
            total_labor = float(self.total_labor_var.get())
            effective_fund = float(self.effective_fund_var.get())

            if total_labor <= 0:
                messagebox.showerror("Ошибка", "Годовые трудозатраты должны быть больше нуля")
                return

            if effective_fund <= 0:
                messagebox.showerror("Ошибка", "Действительный фонд рабочего времени должен быть больше нуля")
                return

            staff_count = self.calculator.calculate_staff_count(total_labor, effective_fund)

            # Обновление результата
            self.result_var.set(f"Необходимая численность техников: {staff_count} человек")

            # Формирование пояснения
            explanation = f"""
Расчет численности техников (механиков) по формуле C = Tобщ / Fд

Исходные данные:
- Годовые трудозатраты на техническое обслуживание всех ИТСО (Tобщ): {total_labor:.2f} часов
- Действительный фонд рабочего времени одного специалиста (Fд): {effective_fund:.2f} часов

Расчет:
C = {total_labor:.2f} / {effective_fund:.2f} = {total_labor / effective_fund:.2f}

Округление до ближайшего целого числа (но не менее 1): {staff_count} человек

Вывод: для технического обслуживания ИТСО требуется {staff_count} техников (механиков).
"""

            # Очистка и вставка пояснения
            self.explanation_text.delete(1.0, tk.END)
            self.explanation_text.insert(tk.END, explanation)

            # Автосохранение после расчета
            self.auto_save()

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка в расчете: {str(e)}")

    def save_settings(self):
        """Сохранение настроек в файл"""
        try:
            # Сбор данных для сохранения
            settings = {
                "main": {
                    "total_labor": self.total_labor_var.get(),
                    "effective_fund": self.effective_fund_var.get()
                },
                "labor": {
                    "cold_days": self.cold_days_var.get(),
                    "warm_days": self.warm_days_var.get(),
                    "norm_labor": self.norm_labor_var.get(),
                    "distance": self.distance_var.get(),
                    "cold_coef": self.cold_coef_var.get(),
                    "warm_coef": self.warm_coef_var.get(),
                    "production_coef": self.production_coef_var.get(),
                    "itso_list": []
                },
                "time_fund": {
                    "days_in_year": self.days_in_year_var.get(),
                    "days_off": self.days_off_var.get(),
                    "work_hours": self.work_hours_var.get(),
                    "combat_training": self.combat_training_var.get(),
                    "daily_activities": self.daily_activities_var.get(),
                    "special_duties": self.special_duties_var.get(),
                    "vacation": self.vacation_var.get()
                },
                "coefficients": {
                    "equipment_coef": self.equipment_coef_var.get(),
                    "electrical_coef": self.electrical_coef_var.get(),
                    "commissioning_coef": self.commissioning_coef_var.get(),
                    "electrostatic_coef": self.electrostatic_coef_var.get(),
                    "explosion_coef": self.explosion_coef_var.get(),
                    "height_coef": self.height_coef_var.get(),
                    "confined_coef": self.confined_coef_var.get(),
                    "special_suit_coef": self.special_suit_coef_var.get()
                }
            }

            # Сохранение списка ИТСО
            for item in self.itso_table.get_children():
                values = self.itso_table.item(item, "values")
                settings["labor"]["itso_list"].append({
                    "name": values[1],
                    "labor": values[2]
                })

            # Сохранение в файл с использованием функции из itso_calculator
            from itso_calculator import save_settings as save_settings_to_file
            if save_settings_to_file(settings):
                self.status_var.set(f"Настройки сохранены: {datetime.datetime.now().strftime('%H:%M:%S')}")
            else:
                self.status_var.set("Ошибка при сохранении настроек")

        except Exception as e:
            self.status_var.set(f"Ошибка сохранения: {str(e)}")

    def load_settings(self):
        """Загрузка настроек из файла"""
        try:
            # Использование функции из itso_calculator для загрузки настроек
            from itso_calculator import load_settings as load_settings_from_file
            settings = load_settings_from_file()

            if not settings:
                self.status_var.set("Файл настроек не найден или пуст. Используются значения по умолчанию.")
                return

            # Загрузка основных настроек
            if "main" in settings:
                self.total_labor_var.set(settings["main"].get("total_labor", "1000"))
                self.effective_fund_var.set(settings["main"].get("effective_fund", "1700"))

            # Загрузка настроек трудозатрат
            if "labor" in settings:
                self.cold_days_var.set(settings["labor"].get("cold_days", "90"))
                self.warm_days_var.set(settings["labor"].get("warm_days", "60"))
                self.norm_labor_var.set(settings["labor"].get("norm_labor", "100"))
                self.distance_var.set(settings["labor"].get("distance", "150"))
                self.cold_coef_var.set(settings["labor"].get("cold_coef", "1.2"))
                self.warm_coef_var.set(settings["labor"].get("warm_coef", "1.1"))
                self.production_coef_var.set(settings["labor"].get("production_coef", "1.0"))

                # Загрузка списка ИТСО
                for itso in settings["labor"].get("itso_list", []):
                    item_count = len(self.itso_table.get_children()) + 1
                    self.itso_table.insert("", "end", values=(item_count, itso.get("name", ""), itso.get("labor", "0")))

                # Обновление суммарных трудозатрат
                self.update_total_labor()

            # Загрузка настроек фонда рабочего времени
            if "time_fund" in settings:
                self.days_in_year_var.set(settings["time_fund"].get("days_in_year", "365"))
                self.days_off_var.set(settings["time_fund"].get("days_off", "104"))
                self.work_hours_var.set(settings["time_fund"].get("work_hours", "8"))
                self.combat_training_var.set(settings["time_fund"].get("combat_training", "120"))
                self.daily_activities_var.set(settings["time_fund"].get("daily_activities", "80"))
                self.special_duties_var.set(settings["time_fund"].get("special_duties", "160"))
                self.vacation_var.set(settings["time_fund"].get("vacation", "240"))

            # Загрузка коэффициентов
            if "coefficients" in settings:
                self.equipment_coef_var.set(settings["coefficients"].get("equipment_coef", "1.0"))
                self.electrical_coef_var.set(settings["coefficients"].get("electrical_coef", "1.0"))
                self.commissioning_coef_var.set(settings["coefficients"].get("commissioning_coef", "1.0"))
                self.electrostatic_coef_var.set(settings["coefficients"].get("electrostatic_coef", "1.0"))
                self.explosion_coef_var.set(settings["coefficients"].get("explosion_coef", "1.0"))
                self.height_coef_var.set(settings["coefficients"].get("height_coef", "1.0"))
                self.confined_coef_var.set(settings["coefficients"].get("confined_coef", "1.0"))
                self.special_suit_coef_var.set(settings["coefficients"].get("special_suit_coef", "1.0"))

            self.status_var.set("Настройки загружены")

        except Exception as e:
            self.status_var.set(f"Ошибка загрузки настроек: {str(e)}")

    def on_closing(self):
        """Обработчик закрытия окна"""
        # Сохранение настроек перед закрытием
        self.save_settings()
        self.root.destroy()

    def setup_auto_save(self):
        """Настройка автосохранения при изменении данных"""
        # Отслеживание изменений в полях ввода
        self.total_labor_var.trace_add("write", lambda *args: self.auto_save())
        self.effective_fund_var.trace_add("write", lambda *args: self.auto_save())
        self.cold_days_var.trace_add("write", lambda *args: self.auto_save())
        self.warm_days_var.trace_add("write", lambda *args: self.auto_save())
        self.norm_labor_var.trace_add("write", lambda *args: self.auto_save())
        self.distance_var.trace_add("write", lambda *args: self.auto_save())
        self.cold_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.warm_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.production_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.days_in_year_var.trace_add("write", lambda *args: self.auto_save())
        self.days_off_var.trace_add("write", lambda *args: self.auto_save())
        self.work_hours_var.trace_add("write", lambda *args: self.auto_save())
        self.combat_training_var.trace_add("write", lambda *args: self.auto_save())
        self.daily_activities_var.trace_add("write", lambda *args: self.auto_save())
        self.special_duties_var.trace_add("write", lambda *args: self.auto_save())
        self.vacation_var.trace_add("write", lambda *args: self.auto_save())
        self.equipment_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.electrical_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.commissioning_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.electrostatic_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.explosion_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.height_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.confined_coef_var.trace_add("write", lambda *args: self.auto_save())
        self.special_suit_coef_var.trace_add("write", lambda *args: self.auto_save())

    def setup_periodic_save(self):
        """Настройка периодического автосохранения"""
        # Автосохранение каждые 5 минут (300000 мс)
        self.root.after(300000, self.periodic_save)

    def periodic_save(self):
        """Периодическое автосохранение"""
        self.save_settings()
        # Повторный запуск таймера
        self.root.after(300000, self.periodic_save)

    def auto_save(self):
        """Автосохранение при изменении данных"""
        # Используем отложенное сохранение, чтобы не сохранять при каждом изменении
        if hasattr(self, "_save_timer"):
            self.root.after_cancel(self._save_timer)

        # Запуск таймера на сохранение через 2 секунды после последнего изменения
        self._save_timer = self.root.after(2000, self.save_settings)


if __name__ == "__main__":
    root = tk.Tk()
    app = ITSOCalculatorApp(root)
    root.mainloop()
