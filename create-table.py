import os
from dotenv import load_dotenv
import pyodbc

load_dotenv()

server = os.getenv("SQL_SERVER")
database = os.getenv("SQL_DATABASE")
username = os.getenv("SQL_USERNAME")
password = os.getenv("SQL_PASSWORD")

conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={server},1433;"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    "Connection Timeout=30;"
)

create_table_sql = """
IF OBJECT_ID('dbo.post', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.posts (
    user_id INT NOT NULL,
    post_id INT NOT NULL PRIMARY KEY,
    title NVARCHAR(255) NOT NULL,
    body NVARCHAR(MAX) NOT NULL
    );
END
"""


def create_posts_table():
    with pyodbc.connect(conn_str) as conn:
        with conn.cursor() as cursor:
            cursor.execute(create_table_sql)
            conn.commit()
            print("Table 'dbo.posts' is ready!")


if __name__ == "__main__":
    try:
        create_posts_table()
    except pyodbc.Error as exc:
        print("Failed to create table:", exc)