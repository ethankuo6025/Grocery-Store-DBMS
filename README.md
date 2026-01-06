# Grocery Store Management & Analytics System
#### Ethan Kuo and Dennis Miczek

## Introduction

This document is the user manual for our Grocery Store DBMS. The system will allow a grocery store to manage products, suppliers, customers, employees, and sales in one place. It will allow the operators to enhance daily operations by providing consistent inventory management and to record sales and update prices. The objective is to automate repetitive tasks, streamline manual labor needs, minimize errors, and provide economic reports and operational analytics.

Our application will be a database-backed system with a basic TUI interface. It will support basic operations (adding, updating, deleting data, query shortcuts) and generate reports about store performance and commonly queried information. The system will be designed for store staff without a technical background and to present reports in a clear and understandable format.

## System Overview

<img width="5044" height="3564" alt="image" src="https://github.com/user-attachments/assets/5f4ee2fd-6a0e-47f0-84f0-bbe1dc5f428e" />

Users of the system include:
- Managers - View reports on sales, inventory, and employees that help them improve daily operations
- Employees - Record data, update product inventory, and manage customer orders 
- Owners - View the economics and operational efficiency of their stores, overseeing how well the managers are performing. 

**Features**: Centralized records: All product, sales, and employee information in one place
**Ease of Use**: Simple commands and reports for non-technical users
**Process Wizard**: processes for all queries are abstracted into a single workflow
**Analytics**: Reports on sales, profit margins, and employee performance
**Reliability**: Error handling and software prevents invalid actions and errors
**Decision Support**: Managers can identify improvements for the store through reports

## Getting Started
### Step 1: Download, install, and setup 

PostgreSQL: https://www.postgresql.org/download/
MacOS: brew install postgresql@17

Once the download and installation are complete, start up Postgres from your terminal if necessary:

| Operating System | Terminal Command                 |
| ---------------- | -------------------------------- |
| Windows          | `net start postgresql-x64-17`    |
| MacOS            | `brew services start postgresql` |


Create a different user separate from the “postgres” superuser

| Operating System   | Terminal Command                                       |
| ------------------ | ------------------------------------------------------ |
| Windows & MacOS    | `createuser -U postgres -W --interactive`              |
| Directly in `psql` | `CREATE ROLE myuser WITH LOGIN PASSWORD 'mypassword';` |

More instructions can be found on the PostgreSQL website.

## Step 2: Setting up Environment

Clone the repository and install the following python libraries:
```
prompt_toolkit==3.0.52
psycopg2==2.9.11
typing_extensions==4.15.0
wcwidth==0.2.14
```

Or simply run `pip install -r requirements.txt`

Next, create `private.py` in the src/ folder using the boilerplate below and plug in your own username and password:
```python
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "grocery_store_db"
DB_USER = USERNAME
DB_PASSWORD = PASSWORD
```

Once you have your postgreSQL credentials initialized, run `python3 setup.py` in the terminal and the database will be created and initialized. 


## Running the Programs

Now, all you have to do is to run `python3 cli.py`. Once connected, run help to reference the list of available commands:

| Help           | View customers  | Update prices                  |
| -------------- | --------------- | ------------------------------ |
| Add employee   | View shifts     | Generate sales report          |
| Add product    | View products   | Generate detailed sales report |
| Add supplier   | View low stock  | Process purchase               |
| Assign shift   | View employees  | Process refund                 |
| Remove product | Search customer |                                |

- At the `query>` prompt, start typing a command; the TUI will autocomplete to a known command name if there is a unique match.
- After you select a command, the system will guide you through any required inputs with prompts.
- For some fields (foreign keys), you pick from a list instead of typing IDs directly.
- Dates must be entered as YYYY-MM-DD.
- Phone numbers must be 10 digits; non-digit characters are stripped, but the result must still be 10 digits.
- Press `Ctrl+Z` at any time to cancel the current operation

## Security Notes
As all inputs are either parameterized or hard-coded for the user to select from, SQL injection is prevented. As the use case is only intended for a small local grocery store, there is also no immediate need to track logins across multiple machines. Furthermore, as only employees and managers are intended to have access to this system there is no need for a login mechanism and anyone with access to the system should be able to freely make modifications. The database credentials are also stored in private.py, which is not committed to version control.

## Query Descriptions

**Help**: displays all available commands.
- Inputs: none.

**Add employee**: add a new employee to the system. 
- Inputs: employee’s first and last name, the immediate supervisor (selected from a list of existing employees), the employee’s position (selected from a list of valid positions), the hiring date (YYYY-MM-DD), phone number, current standing (bad, okay, good, great, exceptional), and the number of times the employee has been the employee of the month.

**Add product**: add a new product to the catalog
- Inputs: product name, brand, supplier (selected from a list of existing suppliers), category (selected from a list of existing categories), unit price, initial stock quantity, and the minimum allowed stock level.

**Add supplier**: add a new supplier to the system
- Inputs: company name, contact’s first and last name, contact’s title, supplier phone number, and supplier email address.

**Assign shift**: assign an employee to a shift
- Inputs: employee (selected from a list of existing employees), shift date (YYYY-MM-DD), shift start time, and shift end time.

**Process refund**: process a customer refund with transaction support
- Inputs: order (selected from a list of existing orders), product from that order (selected from the order’s items), and the quantity to refund.

**View customers**: view customer information
- Inputs: none.

**View shifts**: view shift schedule for a date range
- Inputs: the start and end dates to view (both in YYYY-MM-DD format).

**View products**: view product catalog with category and supplier
- Inputs: none.

**View low stock**: view products with low stock and supplier contact information
- Inputs: none.

**View employees**: view employee information
- Inputs: none.

**Search customer**: search for a customer by phone number
- Inputs: the customer’s phone number.

**Update prices**: update the price of an existing product
- Inputs: product (selected from a list of existing products) and the new unit price.

**Generate sales report**: generates a summarized sales report by product with sorting options. 
- Inputs: the start and end dates (YYYY-MM-DD) to view and the desired sort option (units sold or product name).

**Generate detailed sales report**: joins customers, orders, items, products, categories, suppliers, employees
- Inputs: the report start and end dates (YYYY-MM-DD) to view.

**Process purchase**: record a customer purchase with transaction support. Also allows for directly registering a new customer. 
- Inputs: either an existing customer (selected from a list) or new customer details (first name, last name, phone, optional email), the cashier (selected from a list of existing employees), and one or more items consisting of a product (selected from a list of existing products) and quantity for each.

**Remove product**: mark a product as discontinued. Does not delete the product from the system, simply prevents future purchases. 
- Inputs: product (selected from a list of existing products).	
