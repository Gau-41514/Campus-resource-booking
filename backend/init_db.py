from database import get_connection

def init_db():
    conn = get_connection()
    with open("models.sql", "r") as f:
        conn.executescript(f.read())
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
