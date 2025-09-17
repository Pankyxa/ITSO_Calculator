import tkinter as tk
from itso_gui import ITSOCalculatorApp
import sys
import os


def main():
    # Создание основного окна
    root = tk.Tk()

    # Установка заголовка окна
    root.title("Калькулятор численности техников ИТСО")

    # Установка иконки, если запущено из скомпилированного пакета
    if getattr(sys, 'frozen', False):
        try:
            # Для Windows
            if os.name == 'nt':
                icon_path = os.path.join(os.path.dirname(sys.executable), 'icons/icon.ico')
                if os.path.exists(icon_path):
                    root.iconbitmap(icon_path)
            # Для macOS и Linux иконка обычно устанавливается при компиляции
        except Exception as e:
            print(f"Не удалось установить иконку: {e}")

    # Создание экземпляра приложения
    app = ITSOCalculatorApp(root)

    # Запуск главного цикла обработки событий
    root.mainloop()


if __name__ == "__main__":
    main()