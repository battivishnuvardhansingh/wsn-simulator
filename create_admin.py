import sqlite3
import hashlib

# Connect to correct database
db = sqlite3.connect("users.db")

# Hash password
pwd = hashlib.sha256("admin".encode()).hexdigest()

# Insert first user
db.execute(
    "INSERT INTO users(username, email, password) VALUES (?, ?, ?)",
    ("admin", "admin@example.com", pwd)
)

db.commit()
db.close()

print("User created successfully!")
