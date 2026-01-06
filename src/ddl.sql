SET statement_timeout = 0;
SET lock_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SET check_function_bodies = false;
SET client_min_messages = warning;
SET default_tablespace = '';
SET default_with_oids = false;

--- drop tables
DROP TABLE IF EXISTS items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS employee_shifts CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS positions CASCADE;
DROP TABLE IF EXISTS emails CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;

--- create tables 
CREATE TABLE suppliers (
    supplier_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
    company_name VARCHAR(60) UNIQUE NOT NULL,
    contact_fname VARCHAR(40) NOT NULL,
    contact_lname VARCHAR(40) NOT NULL,
    contact_title VARCHAR(40),
    supplier_phone CHAR(10),
    supplier_email VARCHAR(60),
    CHECK (supplier_phone IS NOT NULL OR supplier_email IS NOT NULL)
);

CREATE TABLE categories (
    category_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_name VARCHAR(40) NOT NULL,
    seasonal BOOLEAN
);

CREATE TABLE products (
    product_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_name VARCHAR(60) NOT NULL,
    brand VARCHAR(40),
    supplier_id INT NOT NULL,
    category_id INT NOT NULL,
    price DECIMAL(8,2) NOT NULL,
    amount_in_stock INT NOT NULL,
    minimum_stock_allowed INT NOT NULL,
    discontinued BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);  

CREATE TABLE customers (
    customer_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_fname VARCHAR(40) NOT NULL,
    customer_lname VARCHAR(40) NOT NULL,
    customer_phone CHAR(10) UNIQUE NOT NULL
);

CREATE TABLE emails (
    customer_id INT NOT NULL,
    customer_email VARCHAR(60) NOT NULL,
    PRIMARY KEY (customer_id, customer_email),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE positions (
    positions_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title VARCHAR(40) UNIQUE NOT NULL,
    monthly_salary DECIMAL(10,2) NOT NULL
);

CREATE TABLE employees (
    employee_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    emp_fname VARCHAR(40) NOT NULL,
    emp_lname VARCHAR(40) NOT NULL,
    immediate_supervisor INT,
    positions_id INT NOT NULL,
    hire_date DATE NOT NULL,
    phone CHAR(10) UNIQUE NOT NULL,
    standing VARCHAR(12) CHECK (standing IN ('bad','okay','good','great','exceptional')),
    emp_of_month_count INT,
    FOREIGN KEY (immediate_supervisor) REFERENCES employees(employee_id),
    FOREIGN KEY (positions_id) REFERENCES positions(positions_id)
);

CREATE TABLE orders (
    order_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INT NOT NULL,
    cashiered_by INT NOT NULL,
    order_date TIMESTAMP NOT NULL,       
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (cashiered_by) REFERENCES employees(employee_id)
);

CREATE TABLE items (
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    PRIMARY KEY (order_id, product_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE employee_shifts (
    employee_id INT NOT NULL,
    shift_date DATE NOT NULL,
    time_in TIME NOT NULL,
    time_out TIME,
    PRIMARY KEY (employee_id, shift_date, time_in),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- index for analytics by category and supplier
CREATE INDEX idx_products_category ON products (category_id);
CREATE INDEX idx_products_supplier ON products (supplier_id);

-- for filtering for analytics, looking up customer orders
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_cashier ON orders(cashiered_by);

-- analytics for best selling products
CREATE INDEX idx_items_product ON items(product_id);

-- checking employees by role/supervision
CREATE INDEX idx_employees_supervisor ON employees(immediate_supervisor);
CREATE INDEX idx_employees_position ON employees(positions_id);

-- checking rosters by day + labor costs
CREATE INDEX idx_employee_shifts_date ON employee_shifts(shift_date);