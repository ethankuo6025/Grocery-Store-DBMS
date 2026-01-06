from prompt_toolkit.key_binding import KeyBindings 
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.shortcuts import clear as clear_screen, choice
import shutil
from decimal import Decimal, InvalidOperation
from datetime import date
from db import get_cursor, test_connection
from query_scripts import (print_help,
                            add_product,
                            process_refund,
                            add_new_customer,
                            add_customer_email,
                            process_purchase,
                            add_supplier,
                            add_employee, 
                            sales_report,
                            detailed_sales_report,
                            update_product_price,
                            discontinue_product,
                            assign_shift,
                            view_low_stock,
                            view_schedule,
                            view_customers,
                            search_customer,
                            view_products,
                            view_employees,
                            delete_customer)

ACTION_DEFS = {
    "help": {
        "function": print_help,
        "args": []
    },
    "add product": {
        "function": add_product,
        "args": [
            ("product_name", "str"),
            ("brand", "str"),
            ("supplier_id", "fk:suppliers.supplier_id->company_name"),
            ("category_id", "fk:categories.category_id->category_name"),
            ("price", "decimal"),
            ("amount_in_stock", "int"),
            ("minimum_stock_allowed", "int"),
        ]
    },
    "process refund": {
        "function": process_refund,
        "args": [
            ("refund", "refund_flow"),
        ]
    },
    "process purchase": {
        "function": process_purchase,
        "args": [
            ("purchase", "purchase_flow"),
        ]
    },
    "add supplier": {
        "function": add_supplier,
        "args": [
            ("company_name", "str"),
            ("contact_fname", "str"),
            ("contact_lname", "str"),
            ("contact_title", "str"),
            ("supplier_phone", "phone"),
            ("supplier_email", "str"),
        ]
    },
    "add employee": {
        "function": add_employee,
        "args": [
            ("emp_fname", "str"),
            ("emp_lname", "str"),
            ("immediate_supervisor", "fk_optional:employees.employee_id->emp_lname|emp_fname"),
            ("positions_id", "fk:positions.positions_id->title|monthly_salary"),
            ("hire_date", "date"),
            ("phone", "phone"),
            ("standing", "enum:bad|okay|good|great|exceptional"),
            ("emp_of_month_count", "int"),
        ]
    },
    "generate sales report": {
        "function": sales_report,
        "args": [
            ("start_date", "date"),
            ("end_date", "date"),
            ("sort_by", "enum:units_sold|product_name"),
        ]
    },
    "generate detailed sales report": {
        "function": detailed_sales_report,
        "args": [
            ("start_date", "date"),
            ("end_date", "date"),
        ]
    },
    "update prices": {
        "function": update_product_price,
        "args": [
            ("product_id", "fk:products.product_id->product_name|price|amount_in_stock"),
            ("price", "decimal"),
        ]
    },
    "remove product": {
        "function": discontinue_product,
        "args": [
            ("product_id", "fk:products.product_id->product_name|amount_in_stock"),
        ]
    },
    "assign shift": {
        "function": assign_shift,
        "args": [
            ("employee_id", "fk:employees.employee_id->emp_lname|emp_fname"),
            ("shift_date", "date"),
            ("time_in", "str"),
            ("time_out", "str"),
        ]
    },
    "view low stock": {
        "function": view_low_stock,
        "args": []
    },
    "view shifts": {
        "function": view_schedule,
        "args": [
            ("start_date", "date"),
            ("end_date", "date"),
        ]
    },
    "view customers": {
        "function": view_customers,
        "args": []
    },
    "view products": {
        "function": view_products,
        "args": []
    },
    "view employees": {
        "function": view_employees,
        "args": []
    },
    "search customer by number": {
        "function": search_customer,
        "args": [
            ("phone_number", "phone"),
        ]
    },
}

MAX_UI_HEIGHT = 20
#global ui state
ui_state = []

class AbortQuery(Exception):
    """thrown when user cancels the current query with Ctrl+Z"""
    pass


kb = KeyBindings()

@kb.add("c-z")
def _(event):
    event.app.exit(exception=AbortQuery())


def header():
    cols, rows = shutil.get_terminal_size(fallback=(100, 24))
    return "=" * cols

def print_header():
    print(header())
    
def reset_ui():
    """helper to reset ui_state"""
    global ui_state
    ui_state = []
    
def add_ui(line):
    """consistency with reset_ui"""
    global ui_state
    ui_state.append(line)

def render_lines(lines):
    reset_ui()
    for line in lines:
        add_ui(line)

def execute_query(query, write):
    with get_cursor(write) as cursor:
        cursor.execute(query)

def print_graphics():
    clear_screen()
    _, rows = shutil.get_terminal_size(fallback=(24, 80))
    usable = max(3, rows - 3)
    visible_lines = ui_state[-min(len(ui_state), min(MAX_UI_HEIGHT, usable)):]

    print_header()
    for line in visible_lines:
        print(line)
    print_header()

def normalize_phone(raw):
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) != 10:
        raise ValueError("phone must be 10 digits")
    return digits

def choose_fk(table, id_col, label_col, extra_cols=None):
    extra_cols = extra_cols or []
    cols = [id_col, label_col] + extra_cols

    with get_cursor(write=False) as cursor:
        cursor.execute(f"SELECT {', '.join(cols)} FROM {table} ORDER BY {label_col}")
        rows = cursor.fetchall()

    if not rows:
        raise RuntimeError(f"No rows found in {table}")

    options = []
    for row in rows:
        pk = row[0]
        label = str(row[1])
        if extra_cols:
            extra = " | ".join(str(v) for v in row[2:])
            label = f"{label} ({extra})"
        options.append((pk, label))

    # value returned is pk
    return choice(
        message=f"choose from {table}:",
        options=options,
        key_bindings=kb
    )

def prompt_nonempty(prompt_text: str) -> str:
    while True:
        val = form_session.prompt(prompt_text).strip()
        if val:
            return val
        print("value cannot be empty.")

def prompt_int(prompt_text: str, min_value=None) -> int:
    while True:
        s = form_session.prompt(prompt_text).strip()
        try:
            v = int(s)
            if min_value is not None and v < min_value:
                print(f"value must be at least {min_value}")
                continue
            return v
        except ValueError:
            print("please enter an integer.")

def prompt_decimal(prompt_text: str, min_value=None) -> Decimal:
    while True:
        s = form_session.prompt(prompt_text).strip()
        try:
            v = Decimal(s)
            if min_value is not None and v < Decimal(min_value):
                print(f"value must be at least {min_value}")
                continue
            return v
        except InvalidOperation:
            print("please enter a number.")

def prompt_date_str(prompt_text: str) -> str:
    """
    prompt for YYYY-MM-DD, return the string (Postgres can parse it directly)
    """
    while True:
        s = form_session.prompt(prompt_text).strip()
        try:
            date.fromisoformat(s)
            return s
        except ValueError:
            print("please enter date as YYYY-MM-DD.")

def run_purchase_flow():
    """wizard to collect (customer_id, cashier_id, items)."""
    # 1) customer: existing or new
    new_customer_id = None
    created_messages = []
    
    try:
        mode = form_session.prompt("use existing customer? [Y/n]> ").strip().lower()
        if mode in ("y", "yes"):
            customer_id = choose_fk(
                table="customers",
                id_col="customer_id",
                label_col="customer_lname",
                extra_cols=["customer_fname", "customer_phone"],
            )
        else:
            # inline add customer
            fname = prompt_nonempty("customer first name> ")
            lname = prompt_nonempty("customer last name> ")
            phone = 0
            while True:
                raw = prompt_nonempty(f"customer phone> ")
                try:
                    phone = normalize_phone(raw)
                    break
                except ValueError:
                    print("please enter 10-digit phone number.")

            email = form_session.prompt("customer email (optional)> ").strip() or None

            customer_id, created_messages = add_new_customer(fname, lname, phone)
            new_customer_id = customer_id
            
            if email:
                created_messages += add_customer_email(customer_id, email)

        # 2) cashier
        cashier_id = choose_fk(
            table="employees",
            id_col="employee_id",
            label_col="emp_lname",
            extra_cols=["emp_fname"],
        )

        # 3) items loop
        items = []
        while True:
            product_id = choose_fk(
                table="products",
                id_col="product_id",
                label_col="product_name",
                extra_cols=["brand", "price", "amount_in_stock"],
            )
            qty = prompt_int("quantity> ", min_value=1)
            items.append((product_id, qty))

            more = form_session.prompt("add another item? [y/N]> ").strip().lower()
            if more not in ("y", "yes"):
                break

        return customer_id, cashier_id, items, created_messages
    
    except AbortQuery or Exception: # any error
        
        if new_customer_id is not None:
            try:
                delete_customer(new_customer_id)
            except Exception as cleanup_err:
                print(f"Warning: failed to delete new customer {new_customer_id}: {cleanup_err}")
        raise


def run_refund_flow():
    """wizard to collect (order_id, product_id, returned_qty)."""
    # optionally could narrow by customer, but simplest: pick order, then item.
    order_id = choose_fk(
        table="orders",
        id_col="order_id",
        label_col="order_id",
        extra_cols=["customer_id", "order_date"],
    )

    # choose product from that order
    with get_cursor(write=False) as cursor:
        cursor.execute(
            """
            SELECT p.product_id, p.product_name, i.quantity
            FROM items i
            JOIN products p ON p.product_id = i.product_id
            WHERE i.order_id = %s
            ORDER BY p.product_name
            """,
            (order_id,),
        )
        rows = cursor.fetchall()

    if not rows:
        raise ValueError(f"order {order_id} has no items")

    options = []
    for pid, name, qty in rows:
        label = f"{name} (qty {qty})"
        options.append((pid, label))

    product_id = choice(
        message=f"choose product from order {order_id}:",
        options=options,
        key_bindings=kb
    )

    returned_qty = prompt_int("quantity to refund> ", min_value=1)
    return order_id, product_id, returned_qty


def run_action(defn):
    func = defn["function"]
    args_spec = defn.get("args", [])

    collected = []
    extra_messages = []

    for (argname, argtype) in args_spec:
        if argtype.startswith("fk:"):
            # format: fk:table.idcol->label|extra|extra
            fk = argtype[3:]
            table, rest = fk.split(".")
            id_col, label_part = rest.split("->")
            labels = label_part.split("|")

            label_col = labels[0]
            extra_cols = labels[1:] if len(labels) > 1 else []

            value = choose_fk(
                table=table,
                id_col=id_col,
                label_col=label_col,
                extra_cols=extra_cols,
            )
            collected.append(value)
        elif argtype == "purchase_flow":
            customer_id, cashier_id, items, created_msgs = run_purchase_flow()
            collected.extend([customer_id, cashier_id, items])
            extra_messages.extend(created_msgs)
        elif argtype == "refund_flow":
            order_id, product_id, returned_qty = run_refund_flow()
            collected.extend([order_id, product_id, returned_qty])
        elif argtype == "str":
            collected.append(
                prompt_nonempty(f"{argname}> ")
            )
        elif argtype == "int":
            collected.append(
                prompt_int(f"{argname}> ", min_value=0)
            )
        elif argtype == "decimal":
            value = prompt_decimal(f"{argname}> ", min_value=0)
            collected.append(str(value))
        elif argtype == "date":
            collected.append(
                prompt_date_str(f"{argname} (YYYY-MM-DD)> ")
            )
        elif argtype == "items":
            # special case for purchase
            items = []
            while True:
                product_id = choose_fk(
                    table="products",
                    id_col="product_id",
                    label_col="product_name",
                    extra_cols=["brand", "price", "amount_in_stock"],
                )
                qty = prompt_int("quantity> ", min_value=1)
                items.append((product_id, qty))

                if form_session.prompt("add another? [y/N]> ").strip().lower() not in ("y", "yes"):
                    break

            collected.append(items)
        elif argtype == "phone":
            while True:
                raw = prompt_nonempty(f"{argname}> ")
                try:
                    collected.append(normalize_phone(raw))
                    break
                except ValueError:
                    print("please enter 10-digit phone number.")
        elif argtype.startswith("enum:"):
            # enum:val1|val2|...
            names = argtype[5:].split("|")
            options = [(name, name) for name in names]
            if argname == "sort_by":
                message = "sort by:"
            else:
                message = "choose from options:"
                
            collected.append(choice(
                message=message,
                options=options,
                key_bindings=kb
            ))
        elif argtype.startswith("fk_optional:"):
            fk = argtype[len("fk_optional:"):]
            table, rest = fk.split(".")
            id_col, label_part = rest.split("->")
            labels = label_part.split("|")
            label_col = labels[0]
            extra_cols = labels[1:] if len(labels) > 1 else []

            use_fk = form_session.prompt(f"{argname}: pick from list? [Y/n]> ").strip().lower()
            if use_fk in ("y", "yes"):
                try:
                    value = choose_fk(
                        table=table,
                        id_col=id_col,
                        label_col=label_col,
                        extra_cols=extra_cols,
                    )
                except RuntimeError:
                    # no rows, fall back to None
                    value = None
            else:
                value = None

            collected.append(value)
        else:
            raise ValueError(f"unknown arg type: {argtype}")

    result = func(*collected)

    lines = []
    if extra_messages:
        lines.extend(extra_messages)

    # normalize output
    if result is None:
        return lines
    if isinstance(result, str):
        lines.append(result)
    else:
        lines.extend(list(result))

    return lines

query_completer = WordCompleter(list(ACTION_DEFS.keys()), sentence=True, ignore_case=True)

def process_query(query: str):
    """processes a given query by grabbing relevant function and running it"""
    q = ACTION_DEFS.get(query)
    if q is None:
        return [f"\"{query}\" is an invalid query. Please try again."]

    try:
        lines = run_action(q)
        return [f"executed {query}"] + lines # just for testing
    except AbortQuery:
        raise # deal with this in main
    except Exception as e:
        return [f"Error while executing \"{query}\": {e}"]
    

def prompt():
    """prompts user for query and returns output after processing"""
    user_query = cmd_session.prompt("query> ")
    
    matches = [q for q in ACTION_DEFS.keys() if q.lower().startswith(user_query)]
    if matches:
        user_query = matches[0]

    return process_query(user_query)

def main(cli=False):
    while True:
        try:
            if cli:
                lines = prompt()
                for line in lines:
                    print(line)
            else:
                lines = prompt()
                render_lines(lines)
                print_graphics()
        except (AbortQuery):
            if cli:
                print("Query cancelled.")
            else:
                render_lines(["Query cancelled."])
                print_graphics()
        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    cmd_session = PromptSession(completer=query_completer, key_bindings=kb)
    form_session = PromptSession(key_bindings=kb)
    print_header()
    print("testing database connection...")
    test_connection()
    _ = input("Press anything to continue...")
    clear_screen()
    print_header()
    main(cli=False)
