-- 1. Adding a new product to the catalog
INSERT INTO products (product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed)
VALUES ('Bananas', 'Dole', 1, 3, 0.49, 120, 20);

-- 2. Updating product prices
UPDATE products SET price = 0.55 WHERE product_id = 3;

-- 3. Deleting discontinued products
UPDATE products SET discontinued = TRUE WHERE product_id = 4;

-- 4. Record a customer purchase
INSERT INTO orders (order_id, customer_id, cashiered_by, date)
VALUES (100, 14, 4, '2025-11-09');
UPDATE products SET amount_in_stock = amount_in_stock - 4
WHERE product_id = 17 AND amount_in_stock >= 4;
INSERT INTO items (order_id, product_id, quantity) VALUES (100, 17, 4);

-- 5. Generate sales report by product
SELECT p.product_id, p.product_name, SUM(i.quantity) AS units_sold
FROM items i 
JOIN orders o ON o.order_id = i.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.date >= '2025-10-01' AND o.date <= '2025-10-31'
GROUP BY p.product_id, p.product_name
ORDER BY units_sold DESC;

-- 6. Add employee
INSERT INTO employees (
    employee_id, emp_fname, emp_lname, immediate_supervisor, 
    positions_id, hire_date, phone, standing, emp_of_month_count
)
VALUES (7, 'John', 'Smith', 1, 2, '2025-11-09', '1234567890', 'okay', 0);

-- 7. Assign employee to shift
INSERT INTO employee_shifts (employee_id, date, time_in, time_out)
VALUES (7, '2025-11-10', '09:01:23');

-- 8. Refund customers
INSERT INTO orders (order_id, customer_id, cashiered_by, date)
VALUES (1002, 42, 7, '2025-11-09');
INSERT INTO items (order_id, product_id, quantity)
VALUES (1002, 100, -2);
UPDATE products
SET amount_in_stock = amount_in_stock + 2
WHERE product_id = 100;

-- 9. Add suppliers
INSERT INTO suppliers (supplier_id, company_name, contact_fname, contact_lname, contact_title, supplier_phone, supplier_email)
VALUES (4, 'Valley Farms', 'Jane', 'Chen', 'Distribution Manager', '2223457839', 'jchen@valleyfarms.com');

-- 10. order new items
SELECT
  p.product_id,
  p.product_name,
  s.company_name,
  s.supplier_phone,
  s.supplier_email
FROM products p
JOIN suppliers s ON s.supplier_id = p.supplier_id
WHERE p.product_id IN (100, 101, 205);
UPDATE products SET amount_in_stock = amount_in_stock + 24 WHERE product_id = 100;
-- etc. for other items once supplier is called/emailed