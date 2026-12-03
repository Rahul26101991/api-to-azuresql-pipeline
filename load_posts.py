import os
from dotenv import load_dotenv
import pyodbc
import requests

from fetch_api import fetch_posts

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

insert_sql = """
IF NOT EXISTS (SELECT 1 FROM dbo.posts WHERE post_id = ?)
BEGIN
    INSERT INTO dbo.posts (user_id, post_id, title, body)
    VALUES (?, ?, ?, ?);
END
"""


def load_posts_to_sql(limit: int = 10):
    rows = fetch_posts(limit=limit)

    with pyodbc.connect(conn_str) as conn:
        with conn.cursor() as cursor:
            inserted_count = 0
            for row in rows:
                params = (
                    row["post_id"],
                    row["user_id"],
                    row["post_id"],
                    row["title"],
                    row["body"],
                )
                cursor.execute(insert_sql, params)
                inserted_count += 1

            conn.commit()
            print(f"Processed {inserted_count} row(s) from API.")

            cursor.execute("SELECT COUNT(*) FROM dbo.posts;")
            total_in_db = cursor.fetchone()[0]
            print("Total rows currently in dbo.posts:", total_in_db)


if __name__ == "__main__":
    try:
        load_posts_to_sql(limit=10)
    except (requests.RequestException, pyodbc.Error) as exc:
        print("Pipeline failed:", exc)