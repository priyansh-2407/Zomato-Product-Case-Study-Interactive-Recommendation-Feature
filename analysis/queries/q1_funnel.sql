-- Q1. Where do sessions drop off on the way to an order?
SELECT 'App Open (Sessions)' AS stage, 1 AS step, COUNT(*) AS sessions FROM sessions
UNION ALL SELECT 'Restaurant Click', 2, SUM(restaurant_clicks > 0) FROM sessions
UNION ALL SELECT 'Menu View',        3, SUM(menu_views > 0)        FROM sessions
UNION ALL SELECT 'Cart Created',     4, SUM(cart_created)          FROM sessions
UNION ALL SELECT 'Checkout Started', 5, SUM(checkout_started)      FROM sessions
UNION ALL SELECT 'Order Completed',  6, SUM(order_completed)       FROM sessions
ORDER BY step;
