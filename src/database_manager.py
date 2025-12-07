"""
Модуль для управления базой данных PostgreSQL
Содержит класс DatabaseManager для подключения и выполнения запросов
"""

import psycopg2
from psycopg2 import sql, Error
from typing import List, Dict, Any, Optional
import os
from datetime import datetime


class DatabaseManager:
    """
    Класс для управления подключением и операциями с базой данных PostgreSQL
    """
    
    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        """
        Инициализация менеджера базы данных
        
        Args:
            host: Хост базы данных
            port: Порт базы данных
            database: Имя базы данных
            user: Имя пользователя
            password: Пароль
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection = None
        self.cursor = None
    
    def connect(self) -> bool:
        """
        Установка соединения с базой данных
        
        Returns:
            True если соединение успешно, False в противном случае
        """
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            self.cursor = self.connection.cursor()
            print(f"✓ Успешное подключение к базе данных '{self.database}'")
            return True
        except Error as e:
            print(f"✗ Ошибка подключения к базе данных: {e}")
            return False
    
    def disconnect(self):
        """
        Закрытие соединения с базой данных
        """
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("✓ Соединение с базой данных закрыто")
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[List[tuple]]:
        """
        Выполнение SQL-запроса
        
        Args:
            query: SQL-запрос
            params: Параметры запроса (опционально)
        
        Returns:
            Результат запроса или None в случае ошибки
        """
        try:
            self.cursor.execute(query, params)
            
            # Если запрос SELECT, возвращаем результаты
            if query.strip().upper().startswith('SELECT'):
                return self.cursor.fetchall()
            
            # Для других запросов (INSERT, UPDATE, DELETE) коммитим изменения
            self.connection.commit()
            return None
            
        except Error as e:
            print(f"✗ Ошибка выполнения запроса: {e}")
            self.connection.rollback()
            return None
    
    def execute_script(self, script_path: str) -> bool:
        """
        Выполнение SQL-скрипта из файла
        
        Args:
            script_path: Путь к файлу со скриптом
        
        Returns:
            True если выполнение успешно, False в противном случае
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as file:
                script = file.read()
            
            self.cursor.execute(script)
            self.connection.commit()
            print(f"✓ Скрипт '{os.path.basename(script_path)}' успешно выполнен")
            return True
            
        except Error as e:
            print(f"✗ Ошибка выполнения скрипта: {e}")
            self.connection.rollback()
            return False
        except FileNotFoundError:
            print(f"✗ Файл '{script_path}' не найден")
            return False
    
    def get_column_names(self) -> List[str]:
        """
        Получение имен столбцов из последнего выполненного запроса
        
        Returns:
            Список имен столбцов
        """
        if self.cursor.description:
            return [desc[0] for desc in self.cursor.description]
        return []
    
    def fetch_as_dict(self, query: str, params: Optional[tuple] = None) -> Optional[List[Dict[str, Any]]]:
        """
        Выполнение запроса и получение результатов в виде списка словарей
        
        Args:
            query: SQL-запрос
            params: Параметры запроса (опционально)
        
        Returns:
            Список словарей с результатами или None в случае ошибки
        """
        try:
            self.cursor.execute(query, params)
            columns = self.get_column_names()
            results = self.cursor.fetchall()
            
            # Преобразование результатов в список словарей
            return [dict(zip(columns, row)) for row in results]
            
        except Error as e:
            print(f"✗ Ошибка выполнения запроса: {e}")
            return None
    
    def print_query_results(self, query: str, title: str = "Результаты запроса"):
        """
        Выполнение запроса и красивый вывод результатов
        
        Args:
            query: SQL-запрос
            title: Заголовок для вывода
        """
        print(f"\n{'='*80}")
        print(f"{title}")
        print(f"{'='*80}")
        
        results = self.fetch_as_dict(query)
        
        if results is None:
            print("✗ Ошибка выполнения запроса")
            return
        
        if not results:
            print("⚠ Результаты не найдены")
            return
        
        # Вывод результатов
        print(f"\nНайдено записей: {len(results)}\n")
        
        for idx, row in enumerate(results, 1):
            print(f"--- Запись {idx} ---")
            for key, value in row.items():
                # Форматирование значений
                if isinstance(value, datetime):
                    value = value.strftime('%Y-%m-%d %H:%M:%S')
                elif isinstance(value, float):
                    value = f"{value:,.2f}"
                
                print(f"  {key}: {value}")
            print()
    
    def get_table_info(self, table_name: str) -> Optional[List[Dict[str, Any]]]:
        """
        Получение информации о структуре таблицы
        
        Args:
            table_name: Имя таблицы
        
        Returns:
            Информация о столбцах таблицы
        """
        query = """
        SELECT 
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default
        FROM 
            information_schema.columns
        WHERE 
            table_name = %s
        ORDER BY 
            ordinal_position;
        """
        return self.fetch_as_dict(query, (table_name,))
    
    def get_table_row_count(self, table_name: str) -> int:
        """
        Получение количества записей в таблице
        
        Args:
            table_name: Имя таблицы
        
        Returns:
            Количество записей
        """
        query = sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table_name))
        result = self.execute_query(query.as_string(self.connection))
        return result[0][0] if result else 0


class QueryExecutor:
    """
    Класс для выполнения тестовых запросов из задания
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Инициализация исполнителя запросов
        
        Args:
            db_manager: Экземпляр DatabaseManager
        """
        self.db = db_manager
    
    def execute_task_1(self):
        """
        Задача 1: Клиенты с заказами в текущем месяце
        """
        query = """
        SELECT 
            c.client_id,
            c.first_name,
            c.last_name,
            c.email,
            c.phone,
            COUNT(DISTINCT o.order_id) AS orders_count,
            SUM(o.total_amount) AS total_order_amount
        FROM 
            clients c
        INNER JOIN 
            orders o ON c.client_id = o.client_id
        WHERE 
            EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE)
            AND EXTRACT(MONTH FROM o.order_date) = EXTRACT(MONTH FROM CURRENT_DATE)
        GROUP BY 
            c.client_id, c.first_name, c.last_name, c.email, c.phone
        ORDER BY 
            total_order_amount DESC;
        """
        self.db.print_query_results(
            query, 
            "ЗАДАЧА 1: Клиенты с заказами в текущем месяце (по убыванию суммы)"
        )
    
    def execute_task_2(self):
        """
        Задача 2: Продукты с ценой выше средней по категории
        """
        query = """
        SELECT 
            p.product_id,
            p.product_name,
            c.category_name,
            p.price,
            ROUND(avg_price.avg_category_price, 2) AS avg_category_price,
            ROUND(p.price - avg_price.avg_category_price, 2) AS price_difference
        FROM 
            products p
        INNER JOIN 
            categories c ON p.category_id = c.category_id
        INNER JOIN (
            SELECT 
                category_id,
                AVG(price) AS avg_category_price
            FROM 
                products
            GROUP BY 
                category_id
        ) AS avg_price ON p.category_id = avg_price.category_id
        WHERE 
            p.price > avg_price.avg_category_price
        ORDER BY 
            p.price ASC;
        """
        self.db.print_query_results(
            query, 
            "ЗАДАЧА 2: Продукты с ценой выше средней по категории"
        )
    
    def execute_task_3(self):
        """
        Задача 3: Заказы с продуктами из категории "Электроника"
        """
        query = """
        SELECT DISTINCT
            o.order_id,
            o.order_date,
            c.first_name || ' ' || c.last_name AS client_name,
            c.email,
            o.total_amount,
            o.status,
            (
                SELECT STRING_AGG(p.product_name, ', ')
                FROM order_items oi
                INNER JOIN products p ON oi.product_id = p.product_id
                INNER JOIN categories cat ON p.category_id = cat.category_id
                WHERE oi.order_id = o.order_id 
                AND cat.category_name = 'Электроника'
            ) AS electronics_products
        FROM 
            orders o
        INNER JOIN 
            clients c ON o.client_id = c.client_id
        INNER JOIN 
            order_items oi ON o.order_id = oi.order_id
        INNER JOIN 
            products p ON oi.product_id = p.product_id
        INNER JOIN 
            categories cat ON p.category_id = cat.category_id
        WHERE 
            cat.category_name = 'Электроника'
        ORDER BY 
            o.order_date ASC;
        """
        self.db.print_query_results(
            query, 
            "ЗАДАЧА 3: Заказы с продуктами из категории 'Электроника'"
        )
    
    def execute_task_4(self):
        """
        Задача 4: Клиенты без заказов в прошлом году
        """
        query = """
        SELECT 
            c.client_id,
            c.first_name,
            c.last_name,
            c.email,
            c.phone,
            c.registration_date,
            (
                SELECT COUNT(*) 
                FROM orders o2 
                WHERE o2.client_id = c.client_id
            ) AS total_orders_count
        FROM 
            clients c
        LEFT JOIN 
            orders o ON c.client_id = o.client_id 
            AND EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE) - 1
        WHERE 
            o.order_id IS NULL
        ORDER BY 
            c.last_name ASC,
            c.first_name ASC;
        """
        self.db.print_query_results(
            query, 
            "ЗАДАЧА 4: Клиенты без заказов в прошлом году (по алфавиту)"
        )
    
    def execute_task_5(self):
        """
        Задача 5: Продукты, которые не были заказаны
        """
        query = """
        SELECT 
            p.product_id,
            p.product_name,
            c.category_name,
            p.price,
            p.stock_quantity,
            p.description
        FROM 
            products p
        INNER JOIN 
            categories c ON p.category_id = c.category_id
        LEFT JOIN 
            order_items oi ON p.product_id = oi.product_id
        WHERE 
            oi.order_item_id IS NULL
        ORDER BY 
            p.product_name ASC;
        """
        self.db.print_query_results(
            query, 
            "ЗАДАЧА 5: Продукты, которые не были заказаны ни разу"
        )
    
    def execute_all_tasks(self):
        """
        Выполнение всех задач по порядку
        """
        print("\n" + "="*80)
        print("ВЫПОЛНЕНИЕ ВСЕХ ТЕСТОВЫХ ЗАПРОСОВ")
        print("="*80)
        
        self.execute_task_1()
        self.execute_task_2()
        self.execute_task_3()
        self.execute_task_4()
        self.execute_task_5()
        
        print("\n" + "="*80)
        print("ВСЕ ЗАПРОСЫ ВЫПОЛНЕНЫ")
        print("="*80 + "\n")
