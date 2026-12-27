
import mysql.connector
import certifi
import streamlit as st
import hashlib
import secrets
import hmac
import queue
import time


# 1. DATABASE CONNECTION

# Connection baar baar banane ke bajaye dobara use hota hai (app tez chalti hai)
_idle = queue.LifoQueue(maxsize=5)


def _new_connection():

    # Online MySQL ki settings Streamlit Secrets se aati hain (GitHub par nahi)
    cfg = st.secrets["mysql"]

    return mysql.connector.connect(
        host=cfg["host"],
        port=int(cfg["port"]),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )


class _Reusable:

    def __init__(self, connection):
        self._connection = connection

    def __getattr__(self, name):
        return getattr(self._connection, name)

    def close(self):
        connection, self._connection = self._connection, None
        if connection is None:
            return
        try:
            connection.rollback()          # adhoora kaam saaf, taza data milta hai
            _idle.put_nowait((connection, time.monotonic()))
        except Exception:
            try:
                connection.close()
            except Exception:
                pass


def get_connection():

    while True:
        try:
            connection, last_used = _idle.get_nowait()
        except queue.Empty:
            return _Reusable(_new_connection())
        # kaafi dair se khali connection ko pehle check karein
        if time.monotonic() - last_used < 60 or connection.is_connected():
            return _Reusable(connection)


# 2. PASSWORD HASHING

def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return salt + ":" + hashed


# 3. PASSWORD VERIFICATION

def verify_password(password, stored_hash):

    try:

        salt, original_hash = stored_hash.split(":", 1)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        ).hex()

        return hmac.compare_digest(
            new_hash,
            original_hash
        )

    except (ValueError, AttributeError):

        return False


# 4. DEFAULT ADMIN ACCOUNTS

def add_default_admins():

    db = get_connection()
    cursor = db.cursor()

    admins = [
        ("UMER_FAROOQ", "Admin 1"),
        ("SAAD_RAZA", "Admin 2"),
        ("SHUMAIL_RAZA", "Admin 3")
    ]

    try:

        for admin_id, name in admins:

            password_hash = hash_password("Admin@123")

            cursor.execute("""
                INSERT IGNORE INTO admins
                (admin_username, full_name, password_hash)
                VALUES (%s, %s, %s)
            """, (
                admin_id,
                name,
                password_hash
            ))

        db.commit()

        print("Admin Accounts Checked Successfully!")

    except Exception as error:

        db.rollback()
        print("Admin Error:", error)

    finally:

        cursor.close()
        db.close()


# 5. DATABASE TESTING

def test_database():

    db = get_connection()
    cursor = db.cursor()

    cursor.execute("SHOW TABLES")

    tables = cursor.fetchall()

    print("Database Connected Successfully!")

    print("\nDatabase Tables:")

    for table in tables:
        print(table[0])

    cursor.close()
    db.close()


# 6. RUN DIRECTLY

if __name__ == "__main__":

    test_database()
    add_default_admins()
