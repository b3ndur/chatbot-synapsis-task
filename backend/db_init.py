import sqlite3, pathlib

DB_PATH = pathlib.Path(__file__).with_name("db.sqlite")

def run_script(conn, path):
    with open(path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        run_script(conn, pathlib.Path(__file__).with_name("models.sql"))
        run_script(conn, pathlib.Path(__file__).with_name("seed_data.sql"))
        conn.commit()
        print(f"Created/updated {DB_PATH}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()