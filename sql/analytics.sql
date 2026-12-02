-- 1. Total sales summary
SELECT
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_items,
    SUM(total_amount) AS total_revenue
FROM sales;

-- 2. Revenue by product
SELECT
    product,
    SUM(quantity) AS units_sold,
    SUM(total_amount) AS revenue
FROM sales
GROUP BY product
ORDER BY revenue DESC;

-- 3. Revenue by city
SELECT
    city,
    COUNT(*) AS total_orders,
    SUM(total_amount) AS revenue
FROM sales
GROUP BY city
ORDER BY revenue DESC;

-- 4. Top customers
SELECT
    customer_name,
    SUM(total_amount) AS total_spent
FROM sales
GROUP BY customer_name
ORDER BY total_spent DESC
LIMIT 10;

-- 5. Average order value
SELECT
    ROUND(AVG(total_amount), 2) AS average_order_value
FROM sales;
