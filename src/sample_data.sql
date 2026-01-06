-- Sample data for testing the grocery store system

-- Insert categories
INSERT INTO categories (category_name, seasonal) VALUES
('Dairy', FALSE),
('Bakery', FALSE),
('Halloween', TRUE),
('Christmas', TRUE),
('Beverages', FALSE),
('Frozen Foods', FALSE),
('Meats', FALSE),
('Snacks', FALSE),
('Canned Goods', FALSE);

-- Insert suppliers
INSERT INTO suppliers (company_name, contact_fname, contact_lname, contact_title, supplier_phone, supplier_email) VALUES
('Tyson Foods', 'John', 'Smith', 'Sales Manager', '8882345555', 'jsmith@tysonfoods.org'),
('Vita D', 'Sarah', 'Williams', 'Regional Distributor', '980042750', 'swilliams@dairydirect.com'),
('Albany Produce', 'Wong', 'Li', 'Distribution Manager', '3105438890', 'wongli@albanyp.com'),
('Pepsi', 'Michael', 'Scott', 'Sales Director', '4203338080', 'mscott@pepsi_distributions.com'),
('East India Encorporated', 'Theodore', 'DiAngelo', 'Sales Director', '4205219900', 'theoangelo@gmail.com');

-- Insert positions
INSERT INTO positions (title, monthly_salary) VALUES
('Store Manager', 5500.00),
('Assistant Manager', 4200.00),
('Cashier', 2800.00),
('Stock Clerk', 3000.00),
('Janitor', 3000.00),
('Bakery Clerk', 3500.00),
('Butchery Clerk', 3500.00);

-- Insert customers
INSERT INTO customers (customer_fname, customer_lname, customer_phone) VALUES
('Ethan', 'Kuo', '5550001234'),
('Dennis', 'Miczek', '5551230000'),
('Carol', 'Miller', '5552340000'),
('David', 'Davidson', '5550002345');

-- Insert emails for customers
INSERT INTO emails (customer_id, customer_email) VALUES
(1, 'ethankuo@gmail.com'),
(1, 'dennismiczek@gmail.com'),
(2, 'cmiller@yahoo.com'),
(3, 'ddavidson222@hotmail.com');

-- Insert products
INSERT INTO products (product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed) VALUES
('Whole Milk 1 Gallon', 'Dairy Pure', 1, 1, 4.99, 80, 15),
('White Bread', 'Wonder', 1, 2, 3.49, 30, 8),
('Bananas', 'Dole', 3, 3, 0.49, 300, 50),
('Orange Juice 64oz', 'Tropicana', 4, 4, 5.99, 40, 10),
('Frozen Pizza', 'DiGiorno', 1, 5, 7.99, 25, 5),
('Ground Beef 160z', 'Angus', 1, 6, 10.99, 18, 30),
('Potato Chips', 'Lays', 1, 7, 4.29, 60, 15),
('Canned Tomatoes', 'Hunt''s', 1, 8, 1.99, 80, 20),
('Greek Yogurt', 'Chobani', 2, 1, 1.49, 45, 25),
('Skyr', 'Chobani', 2, 1, 7.49, 13, 20),
('Sourdough Bread', 'Local Bakery', 1, 2, 4.99, 20, 8);

INSERT INTO products (product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed, discontinued) VALUES
('Hulk Mask (Rubber)', 'Tencent', 5, 3, 9.49, 13, 0, TRUE),
('Iron Man Mask (Plastic)', 'Tencent', 5, 3, 7.99, 4, 0, TRUE);


-- Insert employees 
INSERT INTO employees (emp_fname, emp_lname, immediate_supervisor, positions_id, hire_date, phone, standing, emp_of_month_count) VALUES
('James', 'Anderson', NULL, 1, '2020-01-15', '2108001111', 'exceptional', 5);

INSERT INTO employees (emp_fname, emp_lname, immediate_supervisor, positions_id, hire_date, phone, standing, emp_of_month_count) VALUES
('Maria', 'Rodriguez', 1, 2, '2021-03-20', '2108002222', 'great', 3),
('Kevin', 'Nguyen', 1, 3, '2022-06-10', '2108003333', 'good', 1),
('Ashley', 'Martinez', 2, 3, '2023-01-05', '2107508606', 'okay', 0),
('Chris', 'Holmstead', 2, 5, '2023-08-15', '2104398000', 'good', 0),
('Ryan', 'Garcia', 2, 4, '2023-01-05', '2106304423', 'good', 0),
('Jake', 'Bryson', 2, 5, '2023-08-15', '2103674375', 'good', 0);

-- Insert employee shifts
INSERT INTO employee_shifts (employee_id, shift_date, time_in, time_out) VALUES
(1, '2025-01-06', '08:00:00', '16:00:00'),
(2, '2025-01-06', '08:00:00', '16:00:00'),
(3, '2025-01-06', '09:00:00', '17:00:00'),
(4, '2025-01-06', '12:00:00', '20:00:00'),
(5, '2025-01-06', '06:00:00', '14:00:00');

-- Insert sample orders
INSERT INTO orders (customer_id, cashiered_by, order_date) VALUES
(1, 2, '2025-01-06 10:31:00'),
(2, 3, '2025-01-13 14:23:00'),
(3, 3, '2025-01-17 17:15:00'),
(4, 2, '2025-03-21 15:28:00');

-- Insert order items
INSERT INTO items (order_id, product_id, quantity) VALUES
(1, 1, 2),
(1, 3, 6),
(1, 7, 1),
(2, 4, 1),
(2, 5, 2),
(3, 2, 1),
(3, 6, 2),
(3, 8, 3),
(4, 10, 2),
(4, 1, 2),
(4, 6, 2);