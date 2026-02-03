import psycopg2
from psycopg2 import Error
from contextlib import contextmanager
try:
    from private import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
except ImportError as e:
    print(f"private.py not found or setup incorrectly: {e}")
    exit(1)

def get_connection(db_name=DB_NAME):
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=db_name,
            user=DB_USER,
            password=DB_PASSWORD,
        )
        return conn
    except Error as e:
        print(f"error connecting to database: {e}")
        return None


@contextmanager # allows use in with blocks elsewhere
def get_cursor(write=True, db_name=DB_NAME):
    """
    standard context manager
    
    usage:
        with get_cursor(write=False) as cursor:
            cursor.execute(READ_QUERY)
            rows = cursor.fetchall()
        
        with get_cursor(write=True) as cursor:
            cursor.execute(WRITE_QUERY)
            rows = cursor.fetchall()
    """
    conn = None
    cursor = None
    try:
        conn = get_connection(db_name)
        if conn is None:
            raise Exception("Failed to connect to database")
        cursor = conn.cursor()
        yield cursor
        if write:
            conn.commit()

    except Exception as e: # error handling 
        if conn:
            conn.rollback()
        raise e
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def test_connection(db_name=DB_NAME):
    """
    tests if database connection is working  
    """
    conn = get_connection(db_name) # error handling happens in get_connection
    if conn:
        conn.close()
        print(f"Connection to {db_name} completed successfully.")
        return True
    return False
    
def create_database():
    # connect to default database "postgres"
    conn = None
    try:
        conn = get_connection("postgres")
        if conn is None:
            print("Could not connect to \"postgres\" to create database.")
            return False
        conn.autocommit = True 
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"Database {DB_NAME} created successfully.")
        return True
    except Error as e:
        print(f"Error creating database {DB_NAME}: {e}")
        return False
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    create_database()
