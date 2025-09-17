import os
import sys
import json
import appdirs


class ITSOCalculator:
    """
    Класс для расчета численности техников (механиков) по техническому обслуживанию ИТСО
    """

    def __init__(self):
        # Параметры по умолчанию
        self.days_in_year = 365
        self.days_off = 104
        self.work_hours_per_day = 8

    def calculate_staff_count(self, total_labor, effective_fund):
        """
        Расчет численности техников (механиков)
        по формуле C = Tобщ / Fд

        Args:
            total_labor: Годовые трудозатраты на техническое обслуживание всех ИТСО (Tобщ)
            effective_fund: Действительный фонд рабочего времени одного специалиста (Fд)

        Returns:
            int: Численность техников (механиков)
        """
        if effective_fund <= 0:
            raise ValueError("Действительный фонд рабочего времени должен быть больше нуля")

        staff_count = total_labor / effective_fund

        # Округление до ближайшего целого числа, но не менее 1
        return max(1, round(staff_count))

    def calculate_days_ratio(self, days_count, days_in_year=None):
        """
        Расчет доли дней определенного типа в году

        Args:
            days_count: Количество дней определенного типа
            days_in_year: Количество дней в году

        Returns:
            float: Доля дней определенного типа в году
        """
        if days_in_year is None:
            days_in_year = self.days_in_year

        if days_in_year <= 0:
            raise ValueError("Количество дней в году должно быть больше нуля")

        return days_count / days_in_year

    def calculate_normal_days_ratio(self, cold_days_ratio, warm_days_ratio):
        """
        Расчет доли дней с нормальными климатическими условиями
        по формуле Dнку = 1 - Dхд - Dтд

        Args:
            cold_days_ratio: Доля холодных дней в году (Dхд)
            warm_days_ratio: Доля теплых дней в году (Dтд)

        Returns:
            float: Доля дней с нормальными климатическими условиями
        """
        normal_days_ratio = 1 - cold_days_ratio - warm_days_ratio

        if normal_days_ratio < 0:
            raise ValueError("Сумма долей холодных и теплых дней не может превышать 1")

        return normal_days_ratio

    def calculate_transition_time(self, distance, speed=1.5):
        """
        Расчет времени перехода к ИТСО
        по формуле tп = 2 * S / V

        Args:
            distance: Расстояние до ИТСО в метрах (S)
            speed: Скорость перемещения в м/с (V)

        Returns:
            float: Время перехода в часах
        """
        if distance < 0:
            raise ValueError("Расстояние не может быть отрицательным")

        if speed <= 0:
            raise ValueError("Скорость должна быть больше нуля")

        # Время в секундах
        time_seconds = 2 * distance / speed

        # Перевод в часы
        return time_seconds / 3600

    def calculate_base_labor(self, norm_labor, transition_time, production_coefficient):
        """
        Расчет базовых трудозатрат
        по формуле Tб = (Tг + tп) * Kу

        Args:
            norm_labor: Нормы годовых трудозатрат (Tг)
            transition_time: Время перехода к ИТСО (tп)
            production_coefficient: Общий коэффициент условий производства работ (Kу)

        Returns:
            float: Базовые трудозатраты
        """
        if norm_labor < 0:
            raise ValueError("Нормы трудозатрат не могут быть отрицательными")

        if production_coefficient <= 0:
            raise ValueError("Коэффициент условий производства работ должен быть больше нуля")

        return (norm_labor + transition_time) * production_coefficient

    def calculate_cold_days_labor(self, cold_days_ratio, base_labor, cold_coefficient):
        """
        Расчет трудозатрат в период холодных дней
        по формуле Tхд = Dхд * Tб * Kх

        Args:
            cold_days_ratio: Доля холодных дней в году (Dхд)
            base_labor: Базовые трудозатраты (Tб)
            cold_coefficient: Коэффициент холодных дней (Kх)

        Returns:
            float: Трудозатраты в период холодных дней
        """
        if cold_days_ratio < 0 or cold_days_ratio > 1:
            raise ValueError("Доля холодных дней должна быть в диапазоне от 0 до 1")

        if cold_coefficient <= 0:
            raise ValueError("Коэффициент холодных дней должен быть больше нуля")

        return cold_days_ratio * base_labor * cold_coefficient

    def calculate_warm_days_labor(self, warm_days_ratio, base_labor, warm_coefficient):
        """
        Расчет трудозатрат в период теплых дней
        по формуле Tтд = Dтд * Tб * Kт

        Args:
            warm_days_ratio: Доля теплых дней в году (Dтд)
            base_labor: Базовые трудозатраты (Tб)
            warm_coefficient: Коэффициент теплых дней (Kт)

        Returns:
            float: Трудозатраты в период теплых дней
        """
        if warm_days_ratio < 0 or warm_days_ratio > 1:
            raise ValueError("Доля теплых дней должна быть в диапазоне от 0 до 1")

        if warm_coefficient <= 0:
            raise ValueError("Коэффициент теплых дней должен быть больше нуля")

        return warm_days_ratio * base_labor * warm_coefficient

    def calculate_normal_days_labor(self, normal_days_ratio, base_labor):
        """
        Расчет трудозатрат в период нормальных климатических условий
        по формуле Tнку = Dнку * Tб

        Args:
            normal_days_ratio: Доля дней с нормальными климатическими условиями (Dнку)
            base_labor: Базовые трудозатраты (Tб)

        Returns:
            float: Трудозатраты в период нормальных климатических условий
        """
        if normal_days_ratio < 0 or normal_days_ratio > 1:
            raise ValueError("Доля дней с нормальными климатическими условиями должна быть в диапазоне от 0 до 1")

        return normal_days_ratio * base_labor

    def calculate_unit_labor_hours(self, cold_days_labor, warm_days_labor, normal_days_labor):
        """
        Расчет общих трудозатрат на единицу ИТСО
        по формуле Ti = Tхд + Tтд + Tнку

        Args:
            cold_days_labor: Трудозатраты в период холодных дней (Tхд)
            warm_days_labor: Трудозатраты в период теплых дней (Tтд)
            normal_days_labor: Трудозатраты в период нормальных климатических условий (Tнку)

        Returns:
            float: Общие трудозатраты на единицу ИТСО
        """
        return cold_days_labor + warm_days_labor + normal_days_labor

    def calculate_work_time_norm(self, days_in_year=None, days_off=None, work_hours_per_day=None):
        """
        Расчет годовой нормы рабочего времени
        по формуле Fрв = (d - b) * Vр

        Args:
            days_in_year: Количество дней в году (d)
            days_off: Количество выходных дней (b)
            work_hours_per_day: Продолжительность рабочего дня (Vр)

        Returns:
            float: Годовая норма рабочего времени
        """
        if days_in_year is None:
            days_in_year = self.days_in_year
        if days_off is None:
            days_off = self.days_off
        if work_hours_per_day is None:
            work_hours_per_day = self.work_hours_per_day

        if days_in_year <= 0:
            raise ValueError("Количество дней в году должно быть больше нуля")
        if days_off < 0 or days_off >= days_in_year:
            raise ValueError("Количество выходных дней должно быть неотрицательным и меньше количества дней в году")
        if work_hours_per_day <= 0:
            raise ValueError("Продолжительность рабочего дня должна быть больше нуля")

        return (days_in_year - days_off) * work_hours_per_day

    def calculate_non_productive_time(self, combat_training, daily_activities, special_duties, vacation):
        """
        Расчет годовых непроизводственных затрат рабочего времени
        по формуле Fнп = Fбп + Fрд + Fсо + Fот

        Args:
            combat_training: Затраты на боевую подготовку (Fбп)
            daily_activities: Затраты на мероприятия по распорядку дня (Fрд)
            special_duties: Затраты на специальные обязанности (Fсо)
            vacation: Затраты на отпуск (Fот)

        Returns:
            float: Годовые непроизводственные затраты рабочего времени
        """
        if combat_training < 0 or daily_activities < 0 or special_duties < 0 or vacation < 0:
            raise ValueError("Затраты не могут быть отрицательными")

        return combat_training + daily_activities + special_duties + vacation

    def calculate_effective_fund(self, work_time_norm, non_productive_time):
        """
        Расчет действительного фонда рабочего времени
        по формуле Fд = Fрв - Fнп

        Args:
            work_time_norm: Годовая норма рабочего времени (Fрв)
            non_productive_time: Годовые непроизводственные затраты рабочего времени (Fнп)

        Returns:
            float: Действительный фонд рабочего времени
        """
        effective_fund = work_time_norm - non_productive_time

        # Если получилось отрицательное значение, возвращаем минимальное положительное
        return max(1, effective_fund)

    def calculate_vacation_time(self, basic_vacation, additional_vacation):
        """
        Расчет затрат рабочего времени на отпуск
        по формуле Fот = Fотж1 + Fотж2

        Args:
            basic_vacation: Затраты на ежегодный основной отпуск (Fотж1)
            additional_vacation: Затраты на ежегодные дополнительные отпуска (Fотж2)

        Returns:
            float: Затраты рабочего времени на отпуск
        """
        return basic_vacation + additional_vacation

    def calculate_basic_vacation(self, vacation_days, working_days_ratio, work_hours_per_day=None):
        """
        Расчет затрат на ежегодный основной отпуск
        по формуле Fотж1 = a1 * Dрд * Vр

        Args:
            vacation_days: Количество дней ежегодного основного отпуска (a1)
            working_days_ratio: Доля рабочих дней в отпуске (Dрд)
            work_hours_per_day: Продолжительность рабочего дня (Vр)

        Returns:
            float: Затраты на ежегодный основной отпуск
        """
        if work_hours_per_day is None:
            work_hours_per_day = self.work_hours_per_day

        return vacation_days * working_days_ratio * work_hours_per_day

    def calculate_working_days_ratio(self, days_off_ratio):
        """
        Расчет доли рабочих дней в отпуске
        по формуле Dрд = 1 - Dвых

        Args:
            days_off_ratio: Доля выходных дней в отпуске (Dвых)

        Returns:
            float: Доля рабочих дней в отпуске
        """
        return 1 - days_off_ratio

    def calculate_days_off_ratio(self, days_off=None, days_in_year=None):
        """
        Расчет доли выходных дней
        по формуле Dвых = b/d

        Args:
            days_off: Количество выходных дней (b)
            days_in_year: Количество дней в году (d)

        Returns:
            float: Доля выходных дней
        """
        if days_off is None:
            days_off = self.days_off
        if days_in_year is None:
            days_in_year = self.days_in_year

        if days_in_year == 0:
            raise ValueError("Количество дней в году не может быть равно нулю")

        return days_off / days_in_year

    def calculate_additional_vacation(self, additional_vacation_days, working_days_ratio, work_hours_per_day=None):
        """
        Расчет затрат на ежегодные дополнительные отпуска
        по формуле Fотж2 = a2 * Dрд * Vр

        Args:
            additional_vacation_days: Количество дней дополнительных отпусков (a2)
            working_days_ratio: Доля рабочих дней в отпуске (Dрд)
            work_hours_per_day: Продолжительность рабочего дня (Vр)

        Returns:
            float: Затраты на ежегодные дополнительные отпуска
        """
        if work_hours_per_day is None:
            work_hours_per_day = self.work_hours_per_day

        return additional_vacation_days * working_days_ratio * work_hours_per_day

    def calculate_production_coefficient(self, equipment_coef, electrical_coef, commissioning_coef,
                                         electrostatic_coef, explosion_coef, height_coef,
                                         confined_coef, special_suit_coef):
        """
        Расчет общего коэффициента условий производства работ
        по формуле Kу = Kпр * Kсовр * Kэ * Kсм * Kвзр * Kв * Kст * Kсп

        Args:
            equipment_coef: Коэффициент наличия действующего оборудования (Kпр)
            electrical_coef: Коэффициент выполнения работ на электроустановках под напряжением (Kэ)
            commissioning_coef: Коэффициент совмещения пусконаладочных и строительно-монтажных работ (Kсовр)
            electrostatic_coef: Коэффициент защиты от электростатических и электромагнитных полей (Kсм)
            explosion_coef: Коэффициент выполнения работ на оборудовании во взрывоопасном исполнении (Kвзр)
            height_coef: Коэффициент выполнения работ на высоте (Kв)
            confined_coef: Коэффициент выполнения работ в стесненных условиях (Kст)
            special_suit_coef: Коэффициент выполнения работ в противогазе или специальном костюме (Kсп)

        Returns:
            float: Общий коэффициент условий производства работ
        """
        return (equipment_coef * electrical_coef * commissioning_coef *
                electrostatic_coef * explosion_coef * height_coef *
                confined_coef * special_suit_coef)


# Функции для работы с настройками

def get_settings_path():
    """Получить путь для сохранения настроек в зависимости от платформы и режима запуска"""
    # Проверяем, запущено ли приложение из скомпилированного пакета
    if getattr(sys, 'frozen', False):
        # Если приложение запущено из скомпилированного пакета
        # Используем директорию для данных приложения
        app_name = "ITSOCalculator"
        app_author = "PVI"

        # Получаем директорию для данных приложения
        app_data_dir = appdirs.user_data_dir(app_name, app_author)

        # Создаем директорию, если она не существует
        os.makedirs(app_data_dir, exist_ok=True)

        # Возвращаем путь к файлу настроек
        return os.path.join(app_data_dir, "itso_settings.json")
    else:
        # Если приложение запущено из исходного кода
        # Используем текущую директорию
        return "itso_settings.json"


def save_settings(settings):
    """Сохранить настройки в файл"""
    try:
        settings_path = get_settings_path()
        with open(settings_path, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        return False


def load_settings():
    """Загрузить настройки из файла"""
    try:
        settings_path = get_settings_path()
        if os.path.exists(settings_path):
            with open(settings_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Ошибка загрузки: {e}")
    return {}  # Возвращаем пустой словарь, если файл не существует или произошла ошибка