from getpass import getpass
from database import get_connection
from routes.auth import hash_password

username = input("Admin username: ").strip()
email = input("Admin email: ").strip()
password = getpass("Password (min 6 characters, hidden): ")
if not username or not email or len(password) < 6:
    raise SystemExit("Nothing created. Fill every field; password needs 6+ characters.")
conn = get_connection()
conn.cursor().execute(
    "INSERT INTO Users (username, email, password_hash, role) VALUES (%s, %s, %s, 'admin')",
    (username, email, hash_password(password)))
conn.commit()
print("Admin created.")
