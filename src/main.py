"""
Главный модуль для запуска тестового задания по работе с PostgreSQL
"""

import os
import sys
from database_manager import DatabaseManager, QueryExecutor


def print_header():
    """Вывод заголовка программы"""
    print("\n" + "="*80)
    print(" "*20 + "ТЕСТОВОЕ ЗАДАНИЕ: РАБОТА С POSTGRESQL")
    print("="*80 + "\n")


def print_menu():
    """Вывод главного меню"""
    print("\n" + "-"*80)
    print("МЕНЮ:")
    print("-"*80)
    print("1. Инициализировать базу данных (создать таблицы)")
    print("2. Загрузить тестовые данные")
    print("3. Выполнить все тестовые запросы")
    print("4. Выполнить запрос 1: Клиенты с заказами в текущем месяце")
    print("5. Выполнить запрос 2: Продукты с ценой выше средней")
    print("6. Выполнить запрос 3: Заказы с электроникой")
    print("7. Выполнить запрос 4: Клиенты без заказов в прошлом году")
    print("8. Выполнить запрос 5: Продукты без заказов")
    print("9. Показать статистику базы данных")
    print("0. Выход")
    print("-"*80)


def show_database_stats(db: DatabaseManager):
    """
    Показать статистику базы данных
    
    Args:
        db: Экземпляр DatabaseManager
    """
    print("\n" + "="*80)
    print("СТАТИСТИКА БАЗЫ ДАННЫХ")
    print("="*80 + "\n")
    
    tables = ['clients', 'categories', 'products', 'orders', 'order_items']
    
    for table in tables:
        count = db.get_table_row_count(table)
        print(f"  Таблица '{table}': {count} записей")
    
    print("\n" + "="*80 + "\n")


def main():
    """Главная функция программы"""
    
    # Настройки подключения к базе данных
    # ВАЖНО: Измените эти параметры в соответствии с вашей конфигурацией PostgreSQL
    DB_CONFIG = {
        'host': 'localhost',
        'port': 5432,
        'database': 'test_db',  # Имя вашей базы данных
        'user': 'postgres',      # Имя пользователя
        'password': 'your_password'  # Ваш пароль
    }
    
    print_header()
    
    # Создание менеджера базы данных
    db = DatabaseManager(**DB_CONFIG)
    
    # Подключение к базе данных
    if not db.connect():
        print("\n✗ Не удалось подключиться к базе данных.")
        print("Проверьте настройки подключения в файле main.py")
        return
    
    # Создание исполнителя запросов
    executor = QueryExecutor(db)
    
    # Пути к SQL-файлам
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    schema_path = os.path.join(project_root, 'database', 'schema.sql')
    test_data_path = os.path.join(project_root, 'database', 'test_data.sql')
    
    # Главный цикл программы
    while True:
        print_menu()
        choice = input("\nВыберите действие (0-9): ").strip()
        
        if choice == '1':
            # Инициализация базы данных
            print("\n⏳ Создание таблиц...")
            if db.execute_script(schema_path):
                print("✓ База данных успешно инициализирована")
            else:
                print("✗ Ошибка при инициализации базы данных")
        
        elif choice == '2':
            # Загрузка тестовых данных
            print("\n⏳ Загрузка тестовых данных...")
            if db.execute_script(test_data_path):
                print("✓ Тестовые данные успешно загружены")
                show_database_stats(db)
            else:
                print("✗ Ошибка при загрузке тестовых данных")
        
        elif choice == '3':
            # Выполнение всех тестовых запросов
            executor.execute_all_tasks()
        
        elif choice == '4':
            # Запрос 1
            executor.execute_task_1()
        
        elif choice == '5':
            # Запрос 2
            executor.execute_task_2()
        
        elif choice == '6':
            # Запрос 3
            executor.execute_task_3()
        
        elif choice == '7':
            # Запрос 4
            executor.execute_task_4()
        
        elif choice == '8':
            # Запрос 5
            executor.execute_task_5()
        
        elif choice == '9':
            # Статистика базы данных
            show_database_stats(db)
        
        elif choice == '0':
            # Выход
            print("\n👋 Завершение работы...")
            break
        
        else:
            print("\n⚠ Неверный выбор. Попробуйте снова.")
        
        input("\nНажмите Enter для продолжения...")
    
    # Закрытие соединения
    db.disconnect()
    print("✓ Программа завершена\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Программа прервана пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Произошла ошибка: {e}")
        sys.exit(1)
