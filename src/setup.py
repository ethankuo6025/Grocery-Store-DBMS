from db import get_cursor, test_connection, create_database
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def main():
    """
    Create the database if it doesn't exist.
    """
    if test_connection() == False:
        create_database()
        
    ddl_path = BASE_DIR / "ddl.sql"
    insert_path = BASE_DIR / "sample_data.sql"
    with get_cursor(True) as cursor:
        with open(ddl_path, 'r') as f:
            sql_content = f.read()
            cursor.execute(sql_content)
        
        with open(insert_path, 'r') as f:
            sql_content = f.read()
            cursor.execute(sql_content)
            
    print(f"successfully created database with sample data")
    return True

if __name__ == "__main__":
    main()