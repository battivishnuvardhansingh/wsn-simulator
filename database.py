import sqlite3

DB_NAME = "users.db"

# =========================
# CREATE DATABASE & TABLES
# =========================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Simulation history table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS simulation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            leach_energy REAL,
            spin_energy REAL
        )
    """)

    conn.commit()
    conn.close()


# =========================
# REGISTER USER
# =========================
def register_user(username, email, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


# =========================
# LOGIN USER
# =========================
def validate_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cur.fetchone()
    conn.close()

    return user is not None


# =========================
# SAVE SIMULATION RESULT
# =========================
def save_simulation(leach_energy, spin_energy):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO simulation_history (leach_energy, spin_energy) VALUES (?, ?)",
        (leach_energy, spin_energy)
    )

    conn.commit()
    conn.close()


# =========================
# GET SIMULATION HISTORY
# =========================
def get_simulation_history():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        SELECT leach_energy, spin_energy
        FROM simulation_history
        ORDER BY id DESC
    """)

    data = cur.fetchall()
    conn.close()
    return data
