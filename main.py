# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


import subprocess
import sys
import os


def run_django():
    """Запуск Django сервера"""
    print("Запуск Django сервера...")
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    subprocess.run([sys.executable, "manage.py", "runserver"], check=True)


if __name__ == "__main__":
    # Создаем миграции и применяем их
    print("Применение миграций...")
    subprocess.run([sys.executable, "manage.py", "makemigrations"])
    subprocess.run([sys.executable, "manage.py", "migrate"])

    # Запускаем только Django
    run_django()