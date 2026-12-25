
import mysql.connector
import hashlib
import secrets
import hmac


# 1. DATABASE CONNECTION

def get_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="helpdesk_app",
        password="HelpdeskTest@2026",
        database="university_helpdesk",
        port=3306
    )

    return connection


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
# ---- DEMO MODE ----
class DemoCursor:
    lastrowid = 0
    rowcount = 0
    def execute(self, *args, **kwargs): pass
    def executemany(self, *args, **kwargs): pass
    def fetchone(self): return None
    def fetchall(self): return []
    def fetchmany(self, *args): return []
    def close(self): pass

class DemoConnection:
    def cursor(self, *args, **kwargs): return DemoCursor()
    def commit(self): pass
    def rollback(self): pass
    def close(self): pass
    def is_connected(self): return True

def get_connection():
    return DemoConnection()
