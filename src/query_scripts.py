from db import get_cursor

def format_table(headers, rows):
    """
    returns pretty-printed table
    """
    rows = list(rows)
    if not rows:
        return ["(no rows)"]

    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    header_fmt = " | ".join(f"{{:{w}}}" for w in widths)
    sep = "-+-".join("-" * w for w in widths)
    row_fmt = header_fmt

    lines = [
        header_fmt.format(*headers),
        sep,
    ]
    for row in rows:
        lines.append(row_fmt.format(*[str(c) for c in row]))
    return lines

# "help"
def print_help():
    """print help message"""
    return """Available commands:
    Help              View customers        Update prices
    Add product       View shifts           Generate sales report
    Add supplier      View products         Generate detailed sales report
    Add employee      View low stock        Process purchase
    Assign shift      View employees        Process refund
    Remove product    Search customer"""


# "add product"
def add_product(product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed):
    """add a new product to the catalog."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO products (product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (product_name, brand, supplier_id, category_id, price, amount_in_stock, minimum_stock_allowed),
        )
    return [f"Added product {product_name} @ ${price} x{amount_in_stock}"]


# "process refund"
def process_refund(order_id, product_id, returned_qty):
    """process a customer refund with transaction support."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            SELECT quantity
            FROM items
            WHERE order_id = %s AND product_id = %s
            """,
            (order_id, product_id),
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"order {order_id} has no item for product {product_id}")
        (original_qty,) = row
        if returned_qty > original_qty:
            raise ValueError(
                f"cannot refund {returned_qty}; order only had {original_qty}"
            )

        cursor.execute(
            """
            UPDATE products
               SET amount_in_stock = amount_in_stock + %s
             WHERE product_id = %s
            """,
            (returned_qty, product_id),
        )

        if returned_qty == original_qty:
            cursor.execute(
                """
                DELETE FROM items
                WHERE order_id = %s AND product_id = %s
                """,
                (order_id, product_id),
            )
        else:
            cursor.execute(
                """
                UPDATE items
                   SET quantity = quantity - %s
                 WHERE order_id = %s AND product_id = %s
                """,
                (returned_qty, order_id, product_id),
            )

    return [f"processed refund of {returned_qty} unit(s) from order {order_id}"]

def add_new_customer(customer_fname, customer_lname, phone):
    """create customer, return (id, message_lines)."""

    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO customers (customer_fname, customer_lname, customer_phone)
            VALUES (%s, %s, %s)
            RETURNING customer_id
            """,
            (customer_fname, customer_lname, phone),
        )
        (customer_id,) = cursor.fetchone()

    return customer_id, [f"added customer {customer_fname} {customer_lname} (id={customer_id})"]


def add_customer_email(customer_id, email):
    """attach an email to an existing customer."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO emails (customer_id, customer_email)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
            """,
            (customer_id, email),
        )
    return [f"added email {email} for customer {customer_id}"]


# "process purchase"
def process_purchase(customer_id, cashier_id, items):
    """
    record a customer purchase with transaction support.
    this is a multi-step transaction that:
    1. creates an order
    2. adds items to the order
    3. updates inventory
    
    if any step fails, the entire transaction is rolled back.
    """
    if not items:
        raise ValueError("at least one item is required")

    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO orders (customer_id, cashiered_by, order_date)
            VALUES (%s, %s, NOW())
            RETURNING order_id
            """,
            (customer_id, cashier_id),
        )
        (order_id,) = cursor.fetchone()

        for product_id, qty in items:
            cursor.execute(
                """
                SELECT amount_in_stock, discontinued, product_name
                FROM products
                WHERE product_id = %s
                FOR UPDATE
                """,
                (product_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"product {product_id} does not exist")
            amount_in_stock, discontinued, product_name = row
            if discontinued:
                raise ValueError(f"product {product_name} is discontinued")
            if amount_in_stock < qty:
                raise ValueError(
                    f"insufficient stock for {product_name} "
                    f"(have {amount_in_stock}, need {qty})"
                )

            cursor.execute(
                """
                INSERT INTO items (order_id, product_id, quantity)
                VALUES (%s, %s, %s)
                """,
                (order_id, product_id, qty),
            )
            cursor.execute(
                """
                UPDATE products
                   SET amount_in_stock = amount_in_stock - %s
                 WHERE product_id = %s
                """,
                (qty, product_id),
            )

    return [f"created order {order_id} for customer {customer_id} ({len(items)} item(s))"]


# "add supplier"
def add_supplier(company_name, contact_fname, contact_lname, contact_title, supplier_phone, supplier_email):
    """add a new supplier to the system."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO suppliers (company_name, contact_fname, contact_lname, contact_title, supplier_phone, supplier_email)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (company_name, contact_fname, contact_lname, contact_title, supplier_phone, supplier_email),
        )
    return [f"Added supplier {company_name}"]

def delete_customer(customer_id):
    """Delete a customer by id. Used in process purchase flow."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            "DELETE FROM customers WHERE customer_id = %s",
            (customer_id,),
        )

# "add employee"
def add_employee(emp_fname, emp_lname, immediate_supervisor, positions_id, hire_date, phone, standing, emp_of_month_count):
    """add a new employee to the system."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO employees (emp_fname, emp_lname, immediate_supervisor, positions_id, hire_date, phone, standing, emp_of_month_count)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (emp_fname, emp_lname, immediate_supervisor, positions_id, hire_date, phone, standing, emp_of_month_count),
        )
    return [f"Added employee {emp_fname}"]

# "generate sales report"
def sales_report(start_date, end_date, sort_by):
    """generate a sales report by product with sorting options."""
    with get_cursor(write=False) as cursor:
        order = "DESC" if sort_by == "units_sold" else "ASC"
        cursor.execute(
            f"""
            SELECT p.product_id, p.product_name, SUM(i.quantity) AS units_sold
            FROM items i 
            JOIN orders o ON o.order_id = i.order_id
            JOIN products p ON p.product_id = i.product_id
            WHERE o.order_date >= %s AND o.order_date <= %s
            GROUP BY p.product_id, p.product_name
            ORDER BY {sort_by} {order}
            """,
            (start_date, end_date),
        )
        rows = cursor.fetchall()

    if not rows:
        return [f"no sales between {start_date} and {end_date}"]
    
    total_units = sum(units for _, _, units in rows)
    lines = format_table(["product_id", "product_name", "units_sold"], rows)
    lines.append("")
    lines.append(f"total units sold: {total_units}")
    return lines

def detailed_sales_report(start_date, end_date):
    """joins customers, orders, items, products, categories, suppliers, employees."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT 
                o.order_id,
                o.order_date,
                c.customer_fname,
                c.customer_lname,
                e.emp_fname,
                e.emp_lname,
                p.product_name,
                cat.category_name,
                s.company_name AS supplier,
                i.quantity,
                p.price,
                (i.quantity * p.price) AS line_total
            FROM orders o
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN employees e ON e.employee_id = o.cashiered_by
            JOIN items i ON i.order_id = o.order_id
            JOIN products p ON p.product_id = i.product_id
            JOIN categories cat ON cat.category_id = p.category_id
            JOIN suppliers s ON s.supplier_id = p.supplier_id
            WHERE o.order_date >= %s AND o.order_date <= %s
            ORDER BY o.order_date, o.order_id
            """,
            (start_date, end_date),
        )
        rows = cursor.fetchall()

    if not rows:
        return [f"no orders between {start_date} and {end_date}"]

    return format_table(
        [
            "order_id", "order_date",
            "cust_first", "cust_last",
            "cashier_first", "cashier_last",
            "product", "category", "supplier",
            "qty", "price", "line_total",
        ],
        rows,
    )


# "update prices"
def update_product_price(product_id, new_price):
    """update the price of an existing product."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            UPDATE products SET price = %s WHERE product_id = %s
            """,
            (new_price, product_id)
        )
    return [f"Updated price to ${new_price} for product id {product_id}"]

# "remove product"
def discontinue_product(product_id):
    """mark a product as discontinued (soft delete)."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            UPDATE products SET discontinued = TRUE WHERE product_id = %s
            """,
            (product_id,)
        )
    return [f"Discontinued product id {product_id}"]

# "assign shift"
def assign_shift(employee_id, shift_date, time_in, time_out):
    """assign an employee to a shift."""
    with get_cursor(write=True) as cursor:
        cursor.execute(
            """
            INSERT INTO employee_shifts (employee_id, shift_date, time_in, time_out)
            VALUES (%s, %s, %s, %s)
            """,
            (employee_id, shift_date, time_in, time_out),
        )
    return [f"assigned shift for employee {employee_id} on {shift_date} {time_in}-{time_out}"]

# "view low stock"
def view_low_stock():
    """view products with low stock and supplier contact information."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT product_name, brand, amount_in_stock, minimum_stock_allowed FROM products
            WHERE amount_in_stock < minimum_stock_allowed AND NOT discontinued
            """
        )
        rows = cursor.fetchall()

    if not rows:
        return ["no low-stock products"]

    return format_table(
        ["product_name", "brand", "stock", "min_allowed"],
        rows,
    )

# "view shifts"
def view_schedule(start_date, end_date):
    """view shift schedule for a date range."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT emp_fname, emp_lname, shift_date, time_in, time_out FROM employee_shifts s JOIN employees e ON s.employee_id = e.employee_id
            WHERE shift_date >= %s AND shift_date <= %s
            """,
            (start_date, end_date)
        )
        rows = cursor.fetchall()

    if not rows:
        return [f"no shifts between {start_date} and {end_date}"]

    return format_table(
        ["first_name", "last_name", "date", "time_in", "time_out"],
        rows,
    )

# "view customers"
def view_customers():
    """view customer information."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT customer_id, customer_fname, customer_lname, customer_phone FROM customers
            """
        )
        rows = cursor.fetchall()

    if not rows:
        return ["no customers found"]

    return format_table(
        ["id", "first_name", "last_name", "phone"],
        rows,
    )

# "view employees"
def view_employees():
    """view employee information."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT
                e.employee_id,
                COALESCE(e.emp_fname || ' ' || e.emp_lname, '') AS employee,
                COALESCE(s.emp_fname || ' ' || s.emp_lname, '') AS supervisor,
                p.title,
                p.monthly_salary,
                e.hire_date,
                e.phone,
                e.standing,
                e.emp_of_month_count
            FROM employees e
            LEFT JOIN employees s ON e.immediate_supervisor = s.employee_id
            LEFT JOIN positions p ON p.positions_id = e.positions_id
            ORDER BY e.emp_lname, e.emp_fname
            """
        )
        rows = cursor.fetchall()

    if not rows:
        return ["no employees found"]

    return format_table(
        [
            "id",
            "employee",
            "supervisor",
            "position",
            "monthly_salary",
            "hire_date",
            "phone",
            "standing",
            "emp_of_month_count",
        ],
        rows,
    )

# "view products"
def view_products():
    """view product catalog with category and supplier."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                cat.category_name,
                s.company_name,
                p.price,
                p.amount_in_stock,
                p.minimum_stock_allowed,
                p.discontinued
            FROM products p
            JOIN categories cat ON cat.category_id = p.category_id
            JOIN suppliers s ON s.supplier_id = p.supplier_id
            ORDER BY p.product_name
            """
        )
        rows = cursor.fetchall()

    if not rows:
        return ["no products found"]

    return format_table(
        [
            "id",
            "name",
            "brand",
            "category",
            "supplier",
            "price",
            "stock",
            "min_stock",
            "discontinued",
        ],
        rows,
    )

# "search customer by number"
def search_customer(phone_number):
    """search for a customer by phone number."""
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT customer_id, customer_fname, customer_lname FROM customers
            WHERE customer_phone = %s
            """,
            (phone_number,)
        )
        rows = cursor.fetchall()

    if not rows:
        return [f"no customer found with phone {phone_number}"]

    return format_table(
        ["id", "first_name", "last_name"],
        rows,
    )
