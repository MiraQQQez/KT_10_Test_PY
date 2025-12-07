-- ============================================
-- SQL-запросы для тестового задания
-- ============================================

-- ============================================
-- ЗАДАЧА 1: Выбрать всех клиентов, которые сделали заказы в текущем месяце,
-- и отсортировать их по убыванию общей суммы заказов
-- ============================================

-- Описание: Запрос находит всех клиентов, у которых есть заказы в текущем месяце,
-- вычисляет общую сумму их заказов и сортирует по убыванию суммы

SELECT 
    c.client_id,
    c.first_name,
    c.last_name,
    c.email,
    c.phone,
    COUNT(DISTINCT o.order_id) AS orders_count,  -- Количество заказов
    SUM(o.total_amount) AS total_order_amount    -- Общая сумма заказов
FROM 
    clients c
INNER JOIN 
    orders o ON c.client_id = o.client_id
WHERE 
    -- Фильтр: заказы текущего месяца
    EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE)
    AND EXTRACT(MONTH FROM o.order_date) = EXTRACT(MONTH FROM CURRENT_DATE)
GROUP BY 
    c.client_id, c.first_name, c.last_name, c.email, c.phone
ORDER BY 
    total_order_amount DESC;  -- Сортировка по убыванию суммы


-- ============================================
-- ЗАДАЧА 2: Выбрать все продукты, которые имеют цену выше средней по категории,
-- и отсортировать их по возрастанию цены
-- ============================================

-- Описание: Запрос находит продукты, цена которых превышает среднюю цену
-- в их категории, используя подзапрос для вычисления средней цены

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
    -- Подзапрос: вычисление средней цены по каждой категории
    SELECT 
        category_id,
        AVG(price) AS avg_category_price
    FROM 
        products
    GROUP BY 
        category_id
) AS avg_price ON p.category_id = avg_price.category_id
WHERE 
    p.price > avg_price.avg_category_price  -- Фильтр: цена выше средней
ORDER BY 
    p.price ASC;  -- Сортировка по возрастанию цены


-- ============================================
-- ЗАДАЧА 3: Выбрать все заказы, которые содержат продукты из категории "Электроника",
-- и отсортировать их по дате заказа
-- ============================================

-- Описание: Запрос находит все заказы, в которых есть хотя бы один продукт
-- из категории "Электроника", и показывает детали заказа

SELECT DISTINCT
    o.order_id,
    o.order_date,
    c.first_name || ' ' || c.last_name AS client_name,
    c.email,
    o.total_amount,
    o.status,
    -- Подзапрос: список продуктов из категории "Электроника" в заказе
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
    cat.category_name = 'Электроника'  -- Фильтр: только категория "Электроника"
ORDER BY 
    o.order_date ASC;  -- Сортировка по дате заказа


-- ============================================
-- ЗАДАЧА 4: Выбрать всех клиентов, которые не сделали ни одного заказа в прошлом году,
-- и отсортировать их по алфавиту
-- ============================================

-- Описание: Запрос находит клиентов, у которых нет заказов в прошлом году
-- (2023 год), используя LEFT JOIN и проверку на NULL

SELECT 
    c.client_id,
    c.first_name,
    c.last_name,
    c.email,
    c.phone,
    c.registration_date,
    -- Подзапрос: количество всех заказов клиента (для справки)
    (
        SELECT COUNT(*) 
        FROM orders o2 
        WHERE o2.client_id = c.client_id
    ) AS total_orders_count
FROM 
    clients c
LEFT JOIN 
    orders o ON c.client_id = o.client_id 
    AND EXTRACT(YEAR FROM o.order_date) = EXTRACT(YEAR FROM CURRENT_DATE) - 1  -- Прошлый год
WHERE 
    o.order_id IS NULL  -- Фильтр: нет заказов в прошлом году
ORDER BY 
    c.last_name ASC,    -- Сортировка по фамилии
    c.first_name ASC;   -- Затем по имени


-- ============================================
-- ЗАДАЧА 5: Выбрать все продукты, которые не были заказаны ни разу,
-- и отсортировать их по названию
-- ============================================

-- Описание: Запрос находит продукты, которые никогда не присутствовали
-- ни в одном заказе, используя LEFT JOIN и проверку на NULL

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
    oi.order_item_id IS NULL  -- Фильтр: продукт не был заказан
ORDER BY 
    p.product_name ASC;  -- Сортировка по названию продукта


-- ============================================
-- ДОПОЛНИТЕЛЬНЫЕ АНАЛИТИЧЕСКИЕ ЗАПРОСЫ
-- ============================================

-- Запрос 6: Топ-5 самых популярных продуктов по количеству заказов
SELECT 
    p.product_id,
    p.product_name,
    c.category_name,
    COUNT(DISTINCT oi.order_id) AS times_ordered,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS total_revenue
FROM 
    products p
INNER JOIN 
    categories c ON p.category_id = c.category_id
INNER JOIN 
    order_items oi ON p.product_id = oi.product_id
GROUP BY 
    p.product_id, p.product_name, c.category_name
ORDER BY 
    times_ordered DESC, total_revenue DESC
LIMIT 5;


-- Запрос 7: Статистика по категориям продуктов
SELECT 
    c.category_name,
    COUNT(DISTINCT p.product_id) AS products_count,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    COALESCE(SUM(oi.quantity), 0) AS total_items_sold,
    COALESCE(SUM(oi.subtotal), 0) AS total_revenue,
    ROUND(AVG(p.price), 2) AS avg_product_price
FROM 
    categories c
LEFT JOIN 
    products p ON c.category_id = p.category_id
LEFT JOIN 
    order_items oi ON p.product_id = oi.product_id
GROUP BY 
    c.category_id, c.category_name
ORDER BY 
    total_revenue DESC;


-- Запрос 8: Анализ активности клиентов по месяцам
SELECT 
    TO_CHAR(o.order_date, 'YYYY-MM') AS order_month,
    COUNT(DISTINCT o.client_id) AS unique_clients,
    COUNT(o.order_id) AS total_orders,
    SUM(o.total_amount) AS total_revenue,
    ROUND(AVG(o.total_amount), 2) AS avg_order_amount
FROM 
    orders o
GROUP BY 
    TO_CHAR(o.order_date, 'YYYY-MM')
ORDER BY 
    order_month DESC;
