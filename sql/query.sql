-- Useful queries for `database/ecom.db`
-- Run with sqlite3: `sqlite3 database/ecom.db < sql/query.sql`

-- 1) Basic row counts
SELECT 'customers' AS table, COUNT(*) AS cnt FROM customers;
SELECT 'products' AS table, COUNT(*) AS cnt FROM products;
SELECT 'orders' AS table, COUNT(*) AS cnt FROM orders;
SELECT 'order_items' AS table, COUNT(*) AS cnt FROM order_items;
SELECT 'payments' AS table, COUNT(*) AS cnt FROM payments;

-- 2) Top 10 customers by total paid amount
SELECT c.id,
       c.name,
       c.email,
       COUNT(o.order_id) AS orders_count,
       ROUND(SUM(p.amount),2) AS total_spent
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN payments p ON p.order_id = o.order_id
WHERE p.status = 'paid'
GROUP BY c.id
ORDER BY total_spent DESC
LIMIT 10;

-- 3) Top 10 products by quantity sold (and revenue)
SELECT pr.id,
       pr.name,
       pr.category,
       SUM(oi.quantity) AS total_qty_sold,
       ROUND(SUM(oi.quantity * pr.price),2) AS revenue
FROM products pr
JOIN order_items oi ON oi.product_id = pr.id
GROUP BY pr.id
ORDER BY total_qty_sold DESC
LIMIT 10;

-- 4) Revenue by product category
SELECT pr.category,
       ROUND(SUM(oi.quantity * pr.price),2) AS revenue
FROM products pr
JOIN order_items oi ON oi.product_id = pr.id
GROUP BY pr.category
ORDER BY revenue DESC;

-- 5) Orders per month (YYYY-MM) with revenue (paid)
SELECT strftime('%Y-%m', o.order_date) AS month,
       COUNT(*) AS orders_count,
       ROUND(SUM(COALESCE(p.amount,0)),2) AS revenue
FROM orders o
LEFT JOIN payments p ON p.order_id = o.order_id AND p.status = 'paid'
GROUP BY month
ORDER BY month;

-- 6) Average order value (based on order_items and product prices)
SELECT ROUND(AVG(order_total),2) AS average_order_value FROM (
  SELECT o.order_id, SUM(oi.quantity * pr.price) AS order_total
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  JOIN products pr ON pr.id = oi.product_id
  GROUP BY o.order_id
);

-- 7) Payment status breakdown
SELECT status, COUNT(*) AS count, ROUND(SUM(amount),2) AS total_amount
FROM payments
GROUP BY status
ORDER BY count DESC;

-- 8) Customers with most orders
SELECT c.id, c.name, COUNT(o.order_id) AS orders_count
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id
ORDER BY orders_count DESC
LIMIT 10;

-- 9) Recent orders (last 30 days)
SELECT o.order_id, o.customer_id, c.name AS customer_name, o.order_date, p.amount, p.status
FROM orders o
LEFT JOIN payments p ON p.order_id = o.order_id
LEFT JOIN customers c ON c.id = o.customer_id
WHERE o.order_date >= datetime('now','-30 days')
ORDER BY o.order_date DESC
LIMIT 100;

-- 10) Example: top customers by average order value (min 3 orders)
SELECT c.id, c.name, COUNT(o.order_id) AS orders_count, ROUND(AVG(p.amount),2) AS avg_payment
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN payments p ON p.order_id = o.order_id
WHERE p.status = 'paid'
GROUP BY c.id
HAVING orders_count >= 3
ORDER BY avg_payment DESC
LIMIT 20;
