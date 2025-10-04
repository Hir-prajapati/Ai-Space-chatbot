# auth.py
import sqlite3
import bcrypt
import os
from datetime import datetime

def require_login():
    """Redirect user to Register/Login if not logged in."""
    if not st.session_state.get("user"):
        st.warning("🚫 You must be logged in to chat.")
        st.info("Please **Register** first, then **Login** to continue.")
        st.session_state.page = "Register"  # temporary marker for navigation
        st.stop()


DB_PATH = "users.db"

def init_db():
    """Create users table if not exists."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL,
            full_name TEXT,
            bio TEXT,
            avatar_path TEXT,
            created_at TEXT NOT NULL
        )"""
    )
    conn.commit()
    conn.close()

def hash_password(password: str) -> bytes:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

def verify_password(password: str, pw_hash) -> bool:
    # pw_hash from sqlite may be memoryview
    if isinstance(pw_hash, memoryview):
        pw_hash = pw_hash.tobytes()
    return bcrypt.checkpw(password.encode("utf-8"), pw_hash)

def register_user(username: str, email: str, password: str, full_name: str = None,
                  bio: str = None, avatar_bytes: bytes = None, avatar_filename: str = None):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username=? OR email=?", (username, email))
    if c.fetchone():
        conn.close()
        return False, "Username or email already exists."

    pw_hash = hash_password(password)
    avatar_path = None
    if avatar_bytes and avatar_filename:
        os.makedirs("user_data", exist_ok=True)
        ext = os.path.splitext(avatar_filename)[1] or ".png"
        avatar_path = f"user_data/{username}{ext}"
        with open(avatar_path, "wb") as f:
            f.write(avatar_bytes)

    created_at = datetime.utcnow().isoformat()
    c.execute(
        "INSERT INTO users (username, email, password_hash, full_name, bio, avatar_path, created_at) VALUES (?,?,?,?,?,?,?)",
        (username, email, pw_hash, full_name, bio, avatar_path, created_at),
    )
    conn.commit()
    conn.close()
    return True, "User registered successfully."

def authenticate_user(username_or_email: str, password: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT username, email, password_hash, full_name, bio, avatar_path FROM users WHERE username=? OR email=?",
        (username_or_email, username_or_email),
    )
    row = c.fetchone()
    conn.close()
    if not row:
        return False, "User not found."
    username, email, pw_hash, full_name, bio, avatar_path = row
    if verify_password(password, pw_hash):
        return True, {
            "username": username,
            "email": email,
            "full_name": full_name,
            "bio": bio,
            "avatar_path": avatar_path,
        }
    return False, "Incorrect password."

def get_user(username: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT username, email, full_name, bio, avatar_path, created_at FROM users WHERE username=?",
        (username,),
    )
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    username, email, full_name, bio, avatar_path, created_at = row
    return {
        "username": username,
        "email": email,
        "full_name": full_name,
        "bio": bio,
        "avatar_path": avatar_path,
        "created_at": created_at,
    }

def update_profile(username: str, full_name: str = None, bio: str = None,
                   avatar_bytes: bytes = None, avatar_filename: str = None):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if avatar_bytes and avatar_filename:
        os.makedirs("user_data", exist_ok=True)
        ext = os.path.splitext(avatar_filename)[1] or ".png"
        avatar_path = f"user_data/{username}{ext}"
        with open(avatar_path, "wb") as f:
            f.write(avatar_bytes)
        c.execute("UPDATE users SET avatar_path=? WHERE username=?", (avatar_path, username))

    if full_name is not None:
        c.execute("UPDATE users SET full_name=? WHERE username=?", (full_name, username))
    if bio is not None:
        c.execute("UPDATE users SET bio=? WHERE username=?", (bio, username))

    conn.commit()
    conn.close()
    return True, "Profile updated."

def change_password(username: str, current_password: str, new_password: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT password_hash FROM users WHERE username=?", (username,))
    row = c.fetchone()
    if not row:
        conn.close()
        return False, "User not found."
    pw_hash = row[0]
    if not verify_password(current_password, pw_hash):
        conn.close()
        return False, "Current password incorrect."

    new_hash = hash_password(new_password)
    c.execute("UPDATE users SET password_hash=? WHERE username=?", (new_hash, username))
    conn.commit()
    conn.close()
    return True, "Password changed successfully."
