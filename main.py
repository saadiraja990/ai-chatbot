import streamlit as st
import streamlit.components.v1 as components   # [NEW] shows the animated Visual Lab
import hashlib
import secrets
import base64
import re
import json
import html as html_lib   # [NEW] used to escape names inside HTML
import hmac
import pandas as pd
from pathlib import Path
from datetime import date, datetime, timedelta

from database import get_connection, hash_password, verify_password

# Optional project services already used by the existing project.
try:
    from research_service import search_research_papers
except Exception:
    search_research_papers = None

try:
    from ai_service import generate_response, get_ai_status
except Exception:
    generate_response = None
    get_ai_status = None

# [NEW] image reading (needs the updated ai_service.py)
try:
    from ai_service import extract_text_from_image
except Exception:
    extract_text_from_image = None

# [NEW] voice -> text with automatic language detection (Groq Whisper, Gemini backup)
try:
    from ai_service import transcribe_audio
except Exception:
    transcribe_audio = None

# [NEW] tells us if the last answer really used live web search
try:
    from ai_service import last_call as ai_last_call
except Exception:
    ai_last_call = {"provider": None, "searching": False}

# [NEW] the animated data-structures lab (separate file: ds_visualizer.py)
try:
    from ds_visualizer import get_ds_lab_html, DS_LAB_HEIGHT
except Exception:
    get_ds_lab_html = None
    DS_LAB_HEIGHT = 1700


# ============================================================
# 1. PAGE SETTINGS AND PROJECT PATHS
# ============================================================

st.set_page_config(
    page_title=" Helpdesk AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).parent
ASSETS = BASE_DIR / "assets"


def find_asset(keyword):
    """[NEW] Find an image by keyword (e.g. 'logo', 'campus') in assets/ or next to
    main.py. Works even if the file name has extra text or numbers."""
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    for folder in (ASSETS, BASE_DIR, BASE_DIR / "Assets"):
        if not folder.exists():
            continue
        for candidate in sorted(folder.iterdir()):
            if candidate.is_file() and candidate.suffix.lower() in exts and keyword in candidate.name.lower():
                return candidate
    return ASSETS / f"{keyword}.png"


LOGO = find_asset("logo")
CAMPUS = find_asset("campus")

DEFAULT_STUDENT_PASSWORD = "12345"

ADMIN_DETAILS = {
    "SAAD_RAZA": "Saad Raza",
    "SHUMAIL_RAZA": "Shumail Raza",
    "UMER_FAROOQ": "Umer Farooq",
    "NAYAB_FATIMA": "Nayab Fatima"
}

EXCEL_COLUMNS = [
    "roll_number", "full_name", "university_email", "department",
    "degree_program", "semester", "section", "batch_session"
]

# ============================================================
# 2. DATABASE HELPERS
# ============================================================

def close_db(cursor=None, connection=None):
    try:
        if cursor is not None:
            cursor.close()
    finally:
        if connection is not None:
            connection.close()


def initialize_mysql():
    """Check DB connection and create default admins only when missing."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for admin_id, admin_name in ADMIN_DETAILS.items():
            cursor.execute(
                "SELECT admin_id FROM admins WHERE admin_username = %s",
                (admin_id,)
            )
            if cursor.fetchone() is None:
                cursor.execute(
                    """
                    INSERT INTO admins
                        (admin_username, full_name, password_hash, admin_role, account_status)
                    VALUES (%s, %s, %s, 'Admin', 'Active')
                    """,
                    (admin_id, admin_name, hash_password("Admin@123"))
                )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def load_students_from_db(active_only=True):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        query = """
            SELECT roll_number, full_name, password_hash
            FROM students
        """
        if active_only:
            query += " WHERE account_status = 'Active'"
        query += " ORDER BY roll_number"
        cursor.execute(query)
        rows = cursor.fetchall()
        students, passwords = {}, {}
        for roll_number, full_name, password_hash_value in rows:
            students[roll_number] = full_name
            passwords[roll_number] = password_hash_value
        return students, passwords
    finally:
        close_db(cursor, connection)


def load_admins_from_db():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT admin_username, full_name, password_hash
            FROM admins
            WHERE account_status = 'Active'
            ORDER BY admin_username
            """
        )
        return {
            username: {"name": full_name, "password": password_hash_value}
            for username, full_name, password_hash_value in cursor.fetchall()
        }
    finally:
        close_db(cursor, connection)


def get_student_count():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM students WHERE account_status = 'Active'"
        )
        return cursor.fetchone()[0]
    finally:
        close_db(cursor, connection)


def get_student_records(active_only=False):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        query = """
            SELECT student_id, roll_number, full_name, university_email,
                   department, degree_program, semester, section, batch_session,
                   account_status
            FROM students
        """
        if active_only:
            query += " WHERE account_status = 'Active'"
        query += " ORDER BY roll_number"
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        close_db(cursor, connection)


def import_students_from_excel(uploaded_file):
    try:
        df = pd.read_excel(
            uploaded_file, sheet_name="Students",
            dtype=str, keep_default_na=False
        )
    except ValueError:
        uploaded_file.seek(0)
        df = pd.read_excel(uploaded_file, dtype=str, keep_default_na=False)

    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = [c for c in EXCEL_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing Excel columns: " + ", ".join(missing))

    df = df[EXCEL_COLUMNS].copy()
    for column in EXCEL_COLUMNS:
        df[column] = df[column].astype(str).str.strip()
    df["roll_number"] = df["roll_number"].str.upper()

    required = ["roll_number", "full_name", "department", "degree_program"]
    if (df[required] == "").any().any():
        raise ValueError("Roll Number, Full Name, Department and Degree Program are required.")

    duplicates = df["roll_number"].duplicated(keep=False)
    if duplicates.any():
        ids = sorted(df.loc[duplicates, "roll_number"].unique())
        raise ValueError("Duplicate roll numbers in Excel: " + ", ".join(ids[:10]))

    for value in df["semester"]:
        try:
            n = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid semester value: {value}")
        if n < 0 or n > 255:
            raise ValueError("Semester must be between 0 and 255.")

    added = updated = 0
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for _, row in df.iterrows():
            roll = row["roll_number"]
            cursor.execute(
                "SELECT student_id FROM students WHERE roll_number = %s", (roll,)
            )
            exists = cursor.fetchone()
            values = (
                row["full_name"], row["university_email"] or None,
                row["department"], row["degree_program"], int(row["semester"]),
                row["section"] or None, row["batch_session"] or None
            )
            if exists:
                cursor.execute(
                    """
                    UPDATE students
                    SET full_name=%s, university_email=%s, department=%s,
                        degree_program=%s, semester=%s, section=%s, batch_session=%s
                    WHERE roll_number=%s
                    """,
                    values + (roll,)
                )
                updated += 1
            else:
                cursor.execute(
                    """
                    INSERT INTO students
                    (roll_number, full_name, university_email, department,
                     degree_program, semester, section, batch_session,
                     password_hash, account_status)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'Active')
                    """,
                    (
                        roll, row["full_name"], row["university_email"] or None,
                        row["department"], row["degree_program"], int(row["semester"]),
                        row["section"] or None, row["batch_session"] or None,
                        hash_password(DEFAULT_STUDENT_PASSWORD)
                    )
                )
                added += 1
        connection.commit()
        return added, updated, len(df)
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def add_single_student(roll, name, department, degree, semester,
                       email="", section="", batch=""):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO students
            (roll_number, full_name, university_email, department,
             degree_program, semester, section, batch_session,
             password_hash, account_status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'Active')
            """,
            (
                roll.strip().upper(), name.strip(), email.strip() or None,
                department.strip(), degree.strip(), int(semester),
                section.strip() or None, batch.strip() or None,
                hash_password(DEFAULT_STUDENT_PASSWORD)
            )
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def update_student_record(student_id, name, email, department, degree,
                          semester, section, batch):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            UPDATE students
            SET full_name=%s, university_email=%s, department=%s,
                degree_program=%s, semester=%s, section=%s, batch_session=%s
            WHERE student_id=%s
            """,
            (
                name.strip(), email.strip() or None, department.strip(),
                degree.strip(), int(semester), section.strip() or None,
                batch.strip() or None, student_id
            )
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def deactivate_student(student_id):
    """Soft-delete: preserves student data and related chat records."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "UPDATE students SET account_status='Inactive' WHERE student_id=%s",
            (student_id,)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def reset_student_password(roll_number, new_password):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            UPDATE students SET password_hash=%s
            WHERE roll_number=%s AND account_status='Active'
            """,
            (hash_password(new_password), roll_number)
        )
        if cursor.rowcount == 0:
            raise ValueError("Active student was not found.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def save_student_password(roll, new_hash):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "UPDATE students SET password_hash=%s WHERE roll_number=%s",
            (new_hash, roll)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def save_admin_password(username, new_hash):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "UPDATE admins SET password_hash=%s WHERE admin_username=%s",
            (new_hash, username)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


# ============================================================
# 3. FAQ AND CHAT HISTORY
# ============================================================

DEFAULT_FAQS = [
    {
        "keywords": ["admission", "apply", "application"],
        "answer": "You can apply through the University of Rasul Admissions Portal. Open the Admissions link in the sidebar and follow the official application instructions.",
        "category": "Admissions"
    },
    {
        "keywords": ["admission requirements", "eligibility", "documents"],
        "answer": "Admission requirements depend on your selected degree program. Please check the latest official admission policy.",
        "category": "Admissions"
    },
    {
        "keywords": ["cms", "cms portal", "login"],
        "answer": "You can access the University CMS through the CMS Portal link in the sidebar. Use your university-provided login credentials.",
        "category": "CMS"
    },
    {
        "keywords": ["forgot password", "reset password"],
        "answer": "For CMS password recovery, use the official recovery option if available or contact university IT support. Never share your password.",
        "category": "CMS"
    },
    {
        "keywords": ["roll number", "registration number", "student id"],
        "answer": "Your roll number is provided during registration. Contact your department if you cannot find it.",
        "category": "Student Records"
    },
    {
        "keywords": ["result", "semester result", "gpa", "cgpa", "grades"],
        "answer": "Check your official CMS account for semester results, grades, SGPA and CGPA.",
        "category": "Examinations"
    },
    {
        "keywords": ["exam date", "datesheet", "date sheet", "final exam"],
        "answer": "Confirm examination dates through official university announcements or the CMS Portal.",
        "category": "Examinations"
    },
    {
        "keywords": ["fee", "fee challan", "fee payment", "semester fee"],
        "answer": "For fee challans and dues, check your official CMS account or contact the university accounts office.",
        "category": "Fees"
    },
    {
        "keywords": ["timetable", "class schedule", "class timing"],
        "answer": "Please check the latest timetable shared by your department.",
        "category": "Timetable"
    },
    {
        "keywords": ["department", "faculty", "computer science", "degree program"],
        "answer": "Visit the official University of Rasul website to explore academic departments and degree programs.",
        "category": "Academics"
    },
    {
        "keywords": ["scholarship", "financial aid", "honhaar"],
        "answer": "Scholarship opportunities and eligibility criteria are announced through official university notices and relevant government portals.",
        "category": "Scholarships"
    },
    {
        "keywords": ["university location", "address", "campus location"],
        "answer": "The University of Rasul is located in Rasul, District Mandi Bahauddin, Punjab, Pakistan.",
        "category": "University"
    }
]


def initialize_faqs():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM faqs")
        if cursor.fetchone()[0] == 0:
            for faq in DEFAULT_FAQS:
                cursor.execute(
                    """
                    INSERT INTO faqs (question, keywords, answer, category)
                    VALUES (%s,%s,%s,%s)
                    """,
                    (
                        faq["keywords"][0].title(), json.dumps(faq["keywords"]),
                        faq["answer"], faq["category"]
                    )
                )
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def load_faqs_from_db():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT faq_id, keywords, answer, category FROM faqs ORDER BY faq_id"
        )
        result = []
        for faq_id, keywords_text, answer, category in cursor.fetchall():
            try:
                keywords = json.loads(keywords_text or "[]")
                if not isinstance(keywords, list):
                    keywords = []
            except (ValueError, TypeError):
                keywords = [
                    x.strip().lower()
                    for x in (keywords_text or "").split(",") if x.strip()
                ]
            result.append({
                "faq_id": faq_id, "keywords": keywords,
                "answer": answer, "category": category or "General"
            })
        return result
    finally:
        close_db(cursor, connection)


def update_faq_in_db(faq_id, keywords, answer):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "UPDATE faqs SET keywords=%s, answer=%s WHERE faq_id=%s",
            (json.dumps(keywords), answer, faq_id)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def add_faq_to_db(keywords, answer):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO faqs (question, keywords, answer, category)
            VALUES (%s,%s,%s,'General')
            """,
            (keywords[0].title(), json.dumps(keywords), answer)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def load_chat_history(roll_number, limit=100):
    """Load only the logged-in student's previous conversations."""
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            SELECT ch.user_question, ch.bot_answer
            FROM chat_history ch
            INNER JOIN students s ON s.student_id=ch.student_id
            WHERE s.roll_number=%s
            ORDER BY ch.created_at DESC, ch.chat_id DESC
            LIMIT %s
            """,
            (roll_number, limit)
        )
        rows = cursor.fetchall()
        rows.reverse()
        messages = []
        for question, answer in rows:
            messages.append({"role": "user", "content": question})
            messages.append({"role": "assistant", "content": answer})
        return messages
    finally:
        close_db(cursor, connection)


def save_chat_exchange(roll_number, question, answer):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT student_id FROM students WHERE roll_number=%s",
            (roll_number,)
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError("Student record not found.")
        cursor.execute(
            """
            INSERT INTO chat_history (student_id, user_question, bot_answer)
            VALUES (%s,%s,%s)
            """,
            (row[0], question, answer)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


def clear_student_chat_history(roll_number):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            DELETE ch FROM chat_history ch
            INNER JOIN students s ON s.student_id=ch.student_id
            WHERE s.roll_number=%s
            """,
            (roll_number,)
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        close_db(cursor, connection)


# ============================================================
# 4. AI HELPERS
# ============================================================

def ask_ai(prompt, history=None, use_search=False):
    if generate_response is None:
        return (
            "AI service is not available. Please check that ai_service.py "
            "and its required packages are installed."
        )
    try:
        # [NEW] use_search=True -> live web search (only for general chat questions)
        return generate_response(prompt, history=history, use_search=use_search)
    except TypeError:
        try:
            return generate_response(prompt, history=history)
        except TypeError:
            return generate_response(prompt)
    except Exception as error:
        return f"AI request could not be completed: {error}"


FAQ_STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be", "of", "to", "in", "on", "at", "for",
    "and", "or", "do", "does", "did", "how", "what", "when", "where", "who", "whom", "why", "which",
    "can", "i", "my", "me", "you", "your", "we", "it", "this", "that", "with", "about", "please",
    "tell", "give", "get", "will", "would", "should", "could", "has", "have", "had", "he", "she",
    "they", "there", "from", "by", "as", "any", "some", "kya", "hai", "hain", "ka", "ki", "ke"
}


def get_bot_response(question):
    cleaned = re.sub(r"[^a-z0-9\s]", " ", question.lower())
    # [CHANGED] common words ("is", "the", "of"...) no longer count as a match, otherwise
    # almost any question returned a random FAQ answer and never reached the AI.
    question_words = set(cleaned.split()) - FAQ_STOP_WORDS
    best_answer, best_score = None, 0

    for faq in st.session_state.faqs:
        for keyword in faq["keywords"]:
            keyword = str(keyword).lower().strip()
            if not keyword:
                continue
            if re.search(r"\b" + re.escape(keyword) + r"\b", cleaned):
                return faq["answer"] + "\n\n*📌 From the university FAQ*"
            score = len(question_words.intersection(set(keyword.split()) - FAQ_STOP_WORDS))
            if score > best_score:
                best_score, best_answer = score, faq["answer"]

    # [CHANGED] at least 2 meaningful words must match (was: any 1 word)
    if best_score >= 2 and best_answer:
        return best_answer + "\n\n*📌 From the university FAQ*"

    # Admin ki FAQ AI ko bhi di jati hai, taake Urdu / voice sawal par bhi wahi jawab mile
    faq_info = "\n".join(
        f"- {', '.join(map(str, f['keywords']))}: {f['answer']}" for f in st.session_state.faqs
    )
    # Use the configured AI providers for general academic/university questions.
    prompt = f"""
You are a helpful assistant inside the student portal of University of Rasul,
Mandi Bahauddin, Pakistan. Answer ANY question the student asks (brands, sales,
technology, news, daily life, studies), not only university topics. Never say a
question is outside the university or helpdesk scope. Use live web search when
it is available. Start directly with the answer, short and simple.
Only for university matters: do not invent official dates, fees, rules or
contacts, and suggest verifying through the university website/CMS.
Today's date: {date.today().strftime("%d %B %Y")}.
Official university FAQ (if the question is covered here, answer from it):
{faq_info}
Conversation so far (use it to understand follow-up questions such as "he", "she", "it", "that"):
{build_chat_context()}

Student question: {question}
"""
    # [NEW] the conversation above is what gives the bot a memory
    if generate_response is not None:
        answer = ask_ai(prompt, use_search=True)   # [NEW] live web search for fresh facts
        # [NEW] small honest label under the answer
        if ai_last_call.get("provider") is None:
            return answer
        if ai_last_call.get("searching"):
            return answer + "\n\n*🌐 Checked with live web search*"
        return answer + "\n\n*⚠️ Answered without live search — may be outdated*"
    return (
        "I could not find this in the university FAQ knowledge base. "
        "Please try another wording or contact your department."
    )


def get_image(image_path):
    if image_path.exists():
        with open(image_path, "rb") as file:
            return base64.b64encode(file.read()).decode("utf-8")
    return None


def safe_text(value):
    return str(value or "").strip()


# ============================================================
# 4B. [NEW] EXTRA HELPERS
#     - build_clean_logo()      -> removes the logo's blue background
#     - extract_file_text()     -> reads PDF / Word / Excel / CSV / PPT / TXT
#     - answer_with_document()  -> asks the AI a question about an attached file
#     - transcribe_audio()      -> voice (speech) to text
#     - process_question()      -> one place that sends a question to the bot
# ============================================================

import io

@st.cache_resource(show_spinner=False)
def build_clean_logo(path_str, modified_time):
    """[NEW] Make the logo transparent (remove the dark-blue picture background).
    Works by flood-filling from the 4 corners; the silver shield border stops the
    fill, so only the outside background is removed. Result is cached.
    Returns a base64 PNG string, or None if anything fails (original logo is used)."""
    try:
        from PIL import Image, ImageDraw, ImageFilter
        import numpy as np

        source = Image.open(path_str).convert("RGB")
        work = source.copy()
        marker = (255, 0, 255)
        corners = [(0, 0), (work.width - 1, 0), (0, work.height - 1), (work.width - 1, work.height - 1)]
        for seed in corners:
            if work.getpixel(seed) != marker:
                ImageDraw.floodfill(work, seed, marker, thresh=38)

        pixels = np.array(work)
        is_background = (pixels[:, :, 0] == 255) & (pixels[:, :, 1] == 0) & (pixels[:, :, 2] == 255)
        alpha = Image.fromarray(np.where(is_background, 0, 255).astype("uint8"), "L")
        # erode 1px + soften so there is no dark halo around the edge
        alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))

        result = source.convert("RGBA")
        result.putalpha(alpha)
        box = result.getbbox()
        if box:
            result = result.crop(box)
        result.thumbnail((420, 440))          # small file = faster page
        buffer = io.BytesIO()
        result.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def build_campus_small(path_str, modified_time):
    """[NEW] Campus picture as a small JPEG (about 1200 px wide) for the login page and Ask card."""
    try:
        from PIL import Image
        picture = Image.open(path_str).convert("RGB")
        picture.thumbnail((1200, 900))
        buffer = io.BytesIO()
        picture.save(buffer, format="JPEG", quality=82)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception:
        return None


def extract_file_text(uploaded, max_chars=15000):
    """[NEW] Read text out of an uploaded file. Returns (text, error_message)."""
    name = uploaded.name.lower()
    data = uploaded.getvalue()
    try:
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        elif name.endswith(".docx"):
            from docx import Document
            document = Document(io.BytesIO(data))
            text = "\n".join(p.text for p in document.paragraphs)
            for table in document.tables:
                for row in table.rows:
                    text += "\n" + " | ".join(cell.text for cell in row.cells)
        elif name.endswith(".pptx"):
            from pptx import Presentation
            deck = Presentation(io.BytesIO(data))
            lines = []
            for slide in deck.slides:
                for shape in slide.shapes:
                    if getattr(shape, "has_text_frame", False):
                        lines.append(shape.text_frame.text)
            text = "\n".join(lines)
        elif name.endswith(".xlsx"):
            sheets = pd.read_excel(io.BytesIO(data), sheet_name=None)
            text = "\n\n".join(
                f"[Sheet: {sheet_name}]\n{frame.head(200).to_csv(index=False)}"
                for sheet_name, frame in sheets.items()
            )
        elif name.endswith(".csv"):
            text = pd.read_csv(io.BytesIO(data)).head(300).to_csv(index=False)
        elif name.endswith((".txt", ".md")):
            text = data.decode("utf-8", errors="ignore")
        elif name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
            # [NEW] images: Pillow opens any picture type, Gemini reads the text in it
            if extract_text_from_image is None:
                return "", "Reading images needs the updated ai_service.py (Gemini)."
            from PIL import Image
            picture = Image.open(io.BytesIO(data)).convert("RGB")
            picture.thumbnail((2000, 2000))            # smaller = faster and cheaper
            jpeg_buffer = io.BytesIO()
            picture.save(jpeg_buffer, format="JPEG", quality=90)
            text = extract_text_from_image(jpeg_buffer.getvalue(), "image/jpeg")
        else:
            return "", "This file type cannot be read. Use PDF, Word, Excel, CSV, PowerPoint, TXT or an image."
    except ImportError as error:
        needed = {"pypdf": "pypdf", "docx": "python-docx", "pptx": "python-pptx", "openpyxl": "openpyxl", "PIL": "Pillow"}
        package = needed.get(getattr(error, "name", ""), getattr(error, "name", "a required library"))
        return "", f"Missing library. Install it with: pip install {package}"
    except Exception as error:
        return "", f"Could not read this file: {error}"

    text = text.strip()
    if not text:
        return "", "No readable text found (scanned PDFs and images need OCR)."
    return text[:max_chars], None


def answer_with_document(question, doc_name, doc_text):
    """[NEW] Answer a student's question using the attached document."""
    prompt = f"""
You are Helpdesk AI for University of Rasul, Mandi Bahauddin, Pakistan.
The student attached a file named "{doc_name}". Answer the question using the
document below. If the answer is not in the document, say so clearly.
Do not invent facts.

DOCUMENT:
{doc_text}

STUDENT QUESTION: {question}
"""
    return ask_ai(prompt)


def transcribe_voice(raw_audio_bytes):
    """[NEW] Spoken words -> text. The language (Urdu / Hindi / English) is detected
    automatically by the AI service, so the student does not choose a language."""
    if transcribe_audio is None:
        raise RuntimeError("Voice needs the updated ai_service.py.")
    return transcribe_audio(raw_audio_bytes)


def process_question(question):
    """[NEW] Send a question to the bot (with the attached file if any), keep it
    in the current chat and save it to the student's history in MySQL.
    Used by the chat box AND by the voice 'Send' button."""
    doc = st.session_state.chat_doc
    shown_question = f"📎 {doc['name']}\n\n{question}" if doc else question
    st.session_state.messages.append({"role": "user", "content": shown_question})
    if doc:
        answer = answer_with_document(question, doc["name"], doc["text"])
    else:
        answer = get_bot_response(question)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    try:
        save_chat_exchange(st.session_state.user_id, shown_question, answer)
        st.session_state.chat_save_error = None
        st.session_state.recent_chats = None
    except Exception as error:
        st.session_state.chat_save_error = str(error)


# ---- [NEW] OFFICIAL GRADING POLICY (students admitted Fall 2016 onward) ----
# 90-100 = 4.00 (A+).  50-89: grade point = 2.00 + 0.05 for every mark above 50.
# Letter grades: 50-54 C-, 55-59 C, 60-64 C+, 65-69 B-, 70-74 B, 75-79 B+, 80-84 A-, 85-89 A.
# Below 50 = F (0.00).  The table lists whole marks, so a percentage is rounded
# to the nearest whole mark first (49.5 -> 50).
GRADE_BANDS = [
    (90, "A+"), (85, "A"), (80, "A-"), (75, "B+"), (70, "B"),
    (65, "B-"), (60, "C+"), (55, "C"), (50, "C-")
]

# Subjects that normally have a lab (used only to show a reminder)
LAB_SUBJECT_HINTS = ["information security", "data structure", "artificial intelligence", "computer network"]


def marks_to_grade(percentage):
    """Return (grade_point, letter_grade) for a percentage."""
    whole = int(percentage + 0.5)
    if whole < 50:
        return 0.0, "F"
    if whole >= 90:
        return 4.0, "A+"
    grade_point = round(2.0 + (whole - 50) * 0.05, 2)
    for minimum, letter in GRADE_BANDS:
        if whole >= minimum:
            return grade_point, letter
    return 0.0, "F"


def grade_chip(percent, letter, grade_point):
    """[NEW] coloured grade badge used in the GPA tables."""
    tone = {"A+": "ga", "A": "ga", "A-": "gb", "B+": "gb", "B": "gc", "B-": "gc",
            "C+": "gd", "C": "gd", "C-": "gd", "F": "gf"}.get(letter, "gc")
    return (f'<span class="gchip {tone}"><b>{html_lib.escape(letter)}</b>'
            f'<span>{percent:.1f}% · {grade_point:.2f}</span></span>')


def gpa_pill(gpa):
    """[NEW] GPA number with a small coloured bar (green / amber / red)."""
    tone = "gt-hi" if gpa >= 3.5 else ("gt-mid" if gpa >= 2.5 else "gt-lo")
    width = max(4, min(100, gpa / 4 * 100))
    return (f'<div class="gpa"><span>{gpa:.2f}</span><div class="gbar">'
            f'<i class="{tone}" style="width:{width:.0f}%"></i></div></div>')


def result_table_html(rows):
    """[NEW] Styled results table (replaces the plain st.dataframe)."""
    head = "<tr><th>Subject</th><th>Credits</th><th>Theory</th><th>Lab</th><th>Subject GPA</th></tr>"
    body = "".join(
        f'<tr><td class="sub">{html_lib.escape(r["name"])}</td><td>{r["credit"]}</td>'
        f'<td>{r["theory"]}</td><td>{r["lab"]}</td><td>{r["gpa"]}</td></tr>'
        for r in rows
    )
    return f'<div class="gt-wrap"><table class="gt">{head}{body}</table></div>'


def grading_scale_html():
    """[NEW] The official grading scale as a styled table."""
    scale = [("90 - 100", "A+", "4.00"), ("85 - 89", "A", "3.75 - 3.95"), ("80 - 84", "A-", "3.50 - 3.70"),
             ("75 - 79", "B+", "3.25 - 3.45"), ("70 - 74", "B", "3.00 - 3.20"), ("65 - 69", "B-", "2.75 - 2.95"),
             ("60 - 64", "C+", "2.50 - 2.70"), ("55 - 59", "C", "2.25 - 2.45"), ("50 - 54", "C-", "2.00 - 2.20"),
             ("Below 50", "F", "0.00")]
    body = "".join(
        f'<tr><td class="sub">{m}</td><td>{grade_chip(0, g, 0).split("<span>")[0]}</span></td><td>{gp}</td></tr>'
        for m, g, gp in scale
    )
    return f'<div class="gt-wrap"><table class="gt"><tr><th>Marks %</th><th>Grade</th><th>Grade Point</th></tr>{body}</table></div>'


def to_number(value, default=None):
    """Safe number from a table cell (empty cell -> default)."""
    try:
        if value is None or pd.isna(value):
            return default
        return float(value)
    except Exception:
        return default


def build_chat_context(max_messages=8):
    """[NEW] Recent conversation as text, so the bot understands follow-up
    questions like "is he male or female?" (it remembers who 'he' is)."""
    previous = st.session_state.messages[:-1][-max_messages:]   # without the new question
    lines = []
    for message in previous:
        speaker = "Student" if message["role"] == "user" else "Helpdesk AI"
        lines.append(f"{speaker}: {str(message['content'])[:600]}")
    return "\n".join(lines) if lines else "(this is the first question)"


# ---- [NEW] callbacks used by sidebar buttons / chat toolbar ----
def add_perf_row():
    """[NEW] GPA analyzer: add one more subject row (max 10)."""
    if len(st.session_state.perf_rows) >= 10:
        return
    st.session_state.perf_next_id += 1
    st.session_state.perf_rows.append({"id": st.session_state.perf_next_id})


def remove_perf_row(row_id):
    """[NEW] GPA analyzer: remove a subject row (keeps at least one)."""
    if len(st.session_state.perf_rows) > 1:
        st.session_state.perf_rows = [r for r in st.session_state.perf_rows if r["id"] != row_id]


def do_logout():
    """[NEW] Logout button (now in the sidebar): clears the student's session."""
    for key in [
        "user_id", "user_name", "user_role", "messages", "active_feature", "show_password_form",
        "show_history", "chat_doc", "voice_text", "voice_sig", "perf_rows", "perf_next_id", "recent_chats",
        "quiz_result", "notes_summary", "scholarship_result",
        "research_papers", "research_topic", "research_summary", "planner_tasks"
    ]:
        if key in st.session_state:
            del st.session_state[key]


def ask_suggestion(text):
    """[NEW] The suggestion chips under the Ask box send their text as a question."""
    process_question(text)


def get_recent_chats(limit=4):
    """[NEW] Last few questions for the 'Recent chats' panel (cached until a new question is asked)."""
    if st.session_state.recent_chats is None:
        pairs = []
        try:
            saved = load_chat_history(st.session_state.user_id, limit=30)
            pairs = [(saved[i]["content"], saved[i + 1]["content"]) for i in range(0, len(saved) - 1, 2)]
            pairs.reverse()
        except Exception:
            pairs = []
        st.session_state.recent_chats = pairs[:limit]
    return st.session_state.recent_chats


def go_home():
    st.session_state.active_feature = None
    st.session_state.show_history = False


def go_history():
    st.session_state.active_feature = None
    st.session_state.show_history = True


def open_feature(feature_key):
    st.session_state.active_feature = feature_key
    st.session_state.show_history = False


def remove_chat_doc():
    st.session_state.chat_doc = None
    st.session_state.upload_n += 1


# ============================================================
# 5. INITIALIZE DATABASE AND SESSION
# ============================================================

@st.cache_resource(show_spinner=False)
def setup_database_once():
    """Yeh check sirf app start hone par chalta hai, har click par nahi."""
    initialize_mysql()
    initialize_faqs()
    return True


try:
    setup_database_once()
except Exception as error:
    st.error(
        "MySQL setup failed. Check MySQL Server, database tables and "
        "database.py connection settings."
    )
    st.exception(error)
    st.stop()

# Records sirf pehli dafa load hote hain
try:
    if "students" not in st.session_state:
        st.session_state.students, st.session_state.student_passwords = load_students_from_db()
    if "admins" not in st.session_state:
        st.session_state.admins = load_admins_from_db()
    if "faqs" not in st.session_state:
        st.session_state.faqs = load_faqs_from_db()
except Exception as error:
    st.error("Could not load project records from MySQL.")
    st.exception(error)
    st.stop()

DEFAULT_STATE = {
    "user_id": None,
    "user_name": None,
    "user_role": None,
    "messages": [],
    "active_feature": None,
    "research_papers": [],
    "research_topic": "",
    "research_summary": None,
    "show_password_form": False,
    "planner_tasks": [],
    "quiz_result": None,
    "notes_summary": None,
    "scholarship_result": None,
    # [NEW] values for history page, attached file and voice mode
    "show_history": False,
    "chat_doc": None,
    "upload_n": 0,
    "voice_n": 0,
    "voice_text": "",
    "voice_sig": None,
    "chat_save_error": None,
    # [NEW] GPA analyzer rows
    "perf_rows": [{"id": 1}, {"id": 2}, {"id": 3}],
    "perf_next_id": 3,
    "recent_chats": None
}
for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value


# ============================================================
# 6. WEBSITE DESIGN  --  glossy "Heritage Blue" theme
#    [NEW] Colours come from the two project images:
#    royal blue + silver (logo)  |  brick red + cream (campus)
# ============================================================

campus_small = build_campus_small(str(CAMPUS), CAMPUS.stat().st_mtime) if CAMPUS.exists() else None
campus_image = campus_small or get_image(CAMPUS)
logo_original = get_image(LOGO)

# [NEW] Logo with its background removed (falls back to the original picture)
logo_clean = build_clean_logo(str(LOGO), LOGO.stat().st_mtime) if LOGO.exists() else None
logo_image = logo_clean or logo_original


def bg_style(image_b64, path=None, mime="png"):
    """Inline background-image style (same technique as the original code)."""
    if not image_b64:
        return ""
    if path is not None and path.suffix.lower() in (".jpg", ".jpeg"):
        mime = "jpeg"
    return f"background-image:url(data:image/{mime};base64,{image_b64});"


campus_bg = bg_style(campus_small, None, "jpeg") if campus_small else bg_style(campus_image, CAMPUS)
logo_bg = bg_style(logo_image, None if logo_clean else LOGO)


def card(key):
    """Glossy container. Falls back to a bordered container on older Streamlit."""
    try:
        return st.container(key=key)
    except TypeError:
        return st.container(border=True)


THEME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root{
  --navy:#071a3d; --navy-2:#0d2a5e; --royal:#1f46a8; --sky:#4f7be0;
  --ice:#eef3fb; --brick:#b4532e; --gold:#b4532e; --ivory:#faf6ef; --silver:#c7d2e6;
  --ink:#13213f; --muted:#5b6985; --line:#dde5f2;
}

/* ---------- Base ---------- */
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea,
.stApp button, .stApp select, .stApp th, .stApp td{
  font-family:'Plus Jakarta Sans',system-ui,-apple-system,'Segoe UI',sans-serif;
}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{font-family:'Fraunces',Georgia,serif;color:var(--navy);letter-spacing:-.01em;}
.stApp{
  color:var(--ink);
  background:
    radial-gradient(900px 480px at 92% -8%, rgba(31,70,168,.10), transparent 60%),
    radial-gradient(800px 440px at -6% 100%, rgba(180,83,46,.09), transparent 60%),
    #faf6ef;
}
.block-container{max-width:1280px;padding-top:1.4rem;padding-bottom:3rem;}
[data-testid="stHeader"]{background:transparent;pointer-events:none;}   /* [FIXED] the invisible header no longer swallows clicks */
[data-testid="stToolbar"]{display:none!important;}                        /* [FIXED] "Deploy" bar sat on top of the Change password button */
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{pointer-events:auto;}
#MainMenu, footer{visibility:hidden;}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{
  background:linear-gradient(185deg,#06173a 0%,#0a2556 55%,#0d2f6b 100%);
  border-right:1px solid rgba(255,255,255,.08);min-width:285px;}
[data-testid="stSidebar"] *{color:#fff;}
.sb-logo{width:74%;margin:8px auto 12px;aspect-ratio:1038/1082;background-size:contain;background-repeat:no-repeat;
  background-position:center;filter:drop-shadow(0 14px 26px rgba(0,0,0,.5)) drop-shadow(0 0 22px rgba(79,123,224,.45));}
.sb-title{font-family:'Fraunces',Georgia,serif;font-size:22px;font-weight:700;text-align:center;}
.sb-sub{text-align:center;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#b9c9e8!important;margin-top:2px;}
.sb-divider{height:1px;margin:16px 0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.32),transparent);}
.sb-label{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:#9fb4dd!important;margin:0 4px 8px;font-weight:700;}
.sb-link{display:flex;align-items:center;gap:12px;text-decoration:none!important;padding:11px 14px;margin:8px 0;
  border-radius:15px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.10);
  font-weight:600;font-size:15px;transition:all .22s ease;}
.sb-link:hover{background:rgba(255,255,255,.16);transform:translateX(5px);border-color:rgba(199,210,230,.9);}
.sb-ico{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(135deg,#eef3ff,#c7d2e6);}
.sb-arrow{margin-left:auto;opacity:.7;}
.sb-motto{text-align:center;font-family:'Fraunces',Georgia,serif;font-style:italic;color:#d5e0f6!important;margin-top:14px;letter-spacing:.05em;}
/* sidebar menu buttons (Home / Chat History) */
[data-testid="stSidebar"] .stButton button{
  background:rgba(255,255,255,.09)!important;border:1px solid rgba(255,255,255,.18)!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.2)!important;text-align:left;justify-content:flex-start;}
[data-testid="stSidebar"] .stButton button:hover{background:rgba(255,255,255,.18)!important;border-color:rgba(199,210,230,.9)!important;}
[data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]{
  background:rgba(255,255,255,.2)!important;border-color:#fff!important;box-shadow:inset 3px 0 0 #fff!important;}
[data-testid="stSidebar"] .stButton button[kind="primary"] p,
[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"] p{color:#fff!important;}

/* ---------- Login hero (top banner only) ---------- */
.hero{position:relative;overflow:hidden;border-radius:30px;min-height:300px;padding:38px 48px;margin-bottom:26px;
  display:flex;align-items:center;justify-content:space-between;gap:24px;color:#fff;background:#071a3d;
  box-shadow:0 30px 60px -26px rgba(7,26,61,.6), inset 0 1px 0 rgba(255,255,255,.25);}
.hero>*{position:relative;z-index:2;}
.hero>.hero-bg{position:absolute;inset:0;z-index:0;background-size:cover;background-position:center 42%;background-repeat:no-repeat;}
.hero::before{content:"";position:absolute;inset:0;z-index:1;
  background:linear-gradient(100deg,rgba(5,20,50,.94) 0%,rgba(7,26,61,.78) 40%,rgba(7,26,61,.2) 78%,rgba(7,26,61,.05) 100%);}
.hero::after{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;z-index:3;
  background:linear-gradient(90deg,var(--gold),var(--brick),var(--royal));}
.hero-eyebrow{display:inline-flex;align-items:center;gap:10px;padding:8px 16px;border-radius:999px;
  background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);backdrop-filter:blur(8px);
  font-size:12px;font-weight:700;letter-spacing:.15em;text-transform:uppercase;}
.pulse{width:9px;height:9px;border-radius:50%;background:var(--gold);animation:pulse 2s infinite;}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(217,164,65,.7)}70%{box-shadow:0 0 0 10px rgba(217,164,65,0)}100%{box-shadow:0 0 0 0 rgba(217,164,65,0)}}
.hero-title{font-family:'Fraunces',Georgia,serif;font-size:clamp(38px,5.4vw,66px);font-weight:700;line-height:1.05;
  margin:16px 0 10px;text-shadow:0 4px 24px rgba(0,0,0,.4);}
.hero-title em{color:var(--gold);font-style:italic;}
.hero-sub{max-width:520px;font-size:17px;line-height:1.6;color:#e6eefc;}
.hero-chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px;}
.hero-chip{padding:8px 16px;border-radius:999px;font-size:13px;font-weight:700;background:rgba(255,255,255,.13);
  border:1px solid rgba(255,255,255,.26);backdrop-filter:blur(8px);}
.hero-logo{flex:none;width:230px;height:240px;background-size:contain;background-repeat:no-repeat;background-position:center;
  filter:drop-shadow(0 18px 30px rgba(0,0,0,.55)) drop-shadow(0 0 30px rgba(79,123,224,.6));animation:floaty 6s ease-in-out infinite;}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}

/* ---------- Glossy cards ---------- */
.st-key-login-card, .st-key-pw-card, [class*="st-key-fc-"]{
  position:relative;overflow:hidden;border-radius:24px;padding:26px 28px;
  background:linear-gradient(150deg,rgba(255,255,255,.97),rgba(236,243,255,.84));
  border:1px solid rgba(255,255,255,.85);backdrop-filter:blur(14px);
  box-shadow:inset 0 1px 0 #fff, inset 0 -1px 0 rgba(31,70,168,.08), 0 24px 50px -24px rgba(31,70,168,.5), 0 2px 6px rgba(7,26,61,.06);}
.st-key-login-card::after, .st-key-pw-card::after, [class*="st-key-fc-"]::after{
  content:"";position:absolute;top:0;left:-70%;width:40%;height:100%;pointer-events:none;
  background:linear-gradient(105deg,transparent,rgba(255,255,255,.7),transparent);transform:skewX(-18deg);transition:left .9s ease;}
.st-key-login-card:hover::after, [class*="st-key-fc-"]:hover::after{left:135%;}
.st-key-login-card{padding:34px 36px 26px;}
.st-key-login-card [data-testid="stForm"]{border:0;padding:0;background:transparent;}
[class*="st-key-fc-"]{padding:22px 22px 16px;transition:transform .25s ease,box-shadow .25s ease;
  min-height:272px;justify-content:space-between;}   /* [NEW] equal-height tool cards, "Open" always at the bottom */
[class*="st-key-fc-"]::before{content:"";position:absolute;inset:0 auto 0 0;width:5px;background:var(--c,#1f46a8);}
[class*="st-key-fc-"]:hover{transform:translateY(-6px);box-shadow:inset 0 1px 0 #fff, 0 34px 54px -24px rgba(31,70,168,.65);}
[data-testid="stForm"]{border:1px solid var(--line);border-radius:20px;background:rgba(251,252,255,.8);}

.login-eyebrow{font-size:12px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:var(--brick);}
.login-title{font-family:'Fraunces',Georgia,serif;font-size:32px;font-weight:700;color:var(--navy);margin:4px 0 4px;}
.login-desc{color:var(--muted);font-size:15px;margin-bottom:10px;}

.fcard-icon{width:58px;height:58px;border-radius:18px;display:grid;place-items:center;font-size:27px;margin-bottom:14px;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.8), 0 12px 22px -12px rgba(7,26,61,.5);}
.tint-blue{background:linear-gradient(135deg,#dfe9ff,#b5cbff);}
.tint-gold{background:linear-gradient(135deg,#fff0cf,#f6d58b);}
.tint-brick{background:linear-gradient(135deg,#ffe3d6,#f4b697);}
.tint-green{background:linear-gradient(135deg,#d8f5e6,#9fe0bf);}
.tint-violet{background:linear-gradient(135deg,#e8e1ff,#c4b5fa);}
.tint-teal{background:linear-gradient(135deg,#d3f3f6,#94d9e2);}
.fcard-title{font-family:'Fraunces',Georgia,serif;font-size:20px;font-weight:700;color:var(--navy);line-height:1.25;margin-bottom:6px;}
.fcard-desc{color:var(--muted);font-size:14px;line-height:1.55;min-height:44px;margin-bottom:6px;}

.section-head{margin:6px 0 16px;}
.section-eyebrow{font-size:12px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:var(--brick);}
.section-eyebrow.light{color:#f4c9b2;}
.section-title{font-family:'Fraunces',Georgia,serif;font-size:32px;font-weight:700;color:var(--navy);margin:2px 0;}
.section-desc{color:var(--muted);font-size:15px;}

/* ---------- Top bar (after login) ---------- */
.topbar{display:flex;align-items:center;gap:16px;padding:14px 22px;border-radius:24px;position:relative;overflow:hidden;
  background:linear-gradient(120deg,rgba(255,255,255,.97),rgba(236,243,255,.85));border:1px solid rgba(255,255,255,.9);
  box-shadow:inset 0 1px 0 #fff, 0 20px 44px -26px rgba(7,26,61,.5);}
.topbar-logo{width:58px;height:60px;flex:none;background-size:contain;background-repeat:no-repeat;background-position:center;
  filter:drop-shadow(0 8px 12px rgba(7,26,61,.35));}
.topbar-name{font-family:'Fraunces',Georgia,serif;font-size:23px;font-weight:700;color:var(--navy);line-height:1.2;}
.topbar-meta{font-size:13.5px;color:var(--muted);margin-top:2px;}
.role-pill{display:inline-block;margin-left:10px;padding:3px 12px;border-radius:999px;font-size:11px;font-weight:800;
  letter-spacing:.1em;text-transform:uppercase;vertical-align:middle;color:#fff;background:linear-gradient(135deg,var(--brick),#d9733f);}
.crumb{font-size:14px;color:var(--muted);font-weight:600;}
.crumb b{color:var(--navy);}

/* ---------- Admin ---------- */
.admin-banner{border-radius:26px;padding:30px 34px;color:#fff;margin:8px 0 16px;
  background:linear-gradient(120deg,var(--navy),var(--navy-2) 60%,var(--royal));box-shadow:0 26px 50px -28px rgba(7,26,61,.7), inset 0 1px 0 rgba(255,255,255,.2);}
.admin-title{font-family:'Fraunces',Georgia,serif;font-size:34px;font-weight:700;margin:2px 0;}
.admin-desc{color:#d3e0fa;font-size:15px;}
.stat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:20px;}
.stat-card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:18px 22px;box-shadow:0 14px 30px -22px rgba(7,26,61,.4);}
.stat-card b{display:block;font-family:'Fraunces',Georgia,serif;font-size:32px;color:var(--navy);}
.stat-card span{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:700;}

/* ---------- Chat ---------- */
.empty-chat{text-align:center;padding:30px 20px;border-radius:22px;border:2px dashed #c9d7f2;background:rgba(255,255,255,.6);color:var(--muted);margin-bottom:10px;}
.empty-chat b{display:block;font-family:'Fraunces',Georgia,serif;font-size:21px;color:var(--navy);margin:6px 0;}
.doc-chip{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:999px;font-size:13.5px;font-weight:700;
  color:var(--royal);background:#e6eeff;border:1px solid #c5d6fa;}
[data-testid="stChatMessage"]{border-radius:20px;padding:14px 18px;border:1px solid var(--line);background:#fff;
  box-shadow:0 12px 26px -20px rgba(7,26,61,.4);margin-bottom:8px;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){background:linear-gradient(135deg,#e8f0ff,#f4f8ff);border-color:#cbdaf8;}
[data-testid="stChatInput"]{border-radius:22px;border:2px solid #c3d3f2;background:#fff;box-shadow:0 14px 34px -16px rgba(7,26,61,.35);}
[data-testid="stChatInput"]:focus-within{border-color:var(--royal);}
/* "+" and voice popover buttons */
[data-testid="stPopover"] button{border-radius:999px!important;background:linear-gradient(180deg,#fff,#eaf1ff)!important;
  color:var(--royal)!important;border:1px solid #c5d6fa!important;font-weight:700!important;
  box-shadow:inset 0 1px 0 #fff, 0 10px 20px -14px rgba(31,70,168,.8);}
[data-testid="stPopover"] button p{color:var(--royal)!important;}

/* ---------- Widgets (glossy buttons) ---------- */
.stButton button,[data-testid="stFormSubmitButton"] button{
  border-radius:14px!important;font-weight:700!important;padding:.6rem 1rem!important;border:1px solid transparent!important;
  background-image:linear-gradient(180deg,rgba(255,255,255,.32) 0%,rgba(255,255,255,0) 52%),linear-gradient(135deg,var(--navy-2),var(--royal))!important;
  color:#fff!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.45), 0 14px 24px -14px rgba(31,70,168,.9);transition:all .2s ease;}
.stButton button p,[data-testid="stFormSubmitButton"] button p{color:#fff!important;}
.stButton button:hover,[data-testid="stFormSubmitButton"] button:hover{transform:translateY(-2px);filter:brightness(1.12);}
.stButton button[kind="primary"],.stButton button[data-testid="stBaseButton-primary"]{
  background-image:linear-gradient(180deg,rgba(255,255,255,.32) 0%,rgba(255,255,255,0) 52%),linear-gradient(135deg,var(--brick),#d9733f)!important;}
[class*="st-key-fc-"] .stButton button{background-image:none!important;background:var(--ice)!important;color:var(--royal)!important;
  border:1px solid #c9d8f5!important;box-shadow:none;}
[class*="st-key-fc-"] .stButton button p{color:var(--royal)!important;}
[class*="st-key-fc-"] .stButton button:hover{background-image:linear-gradient(180deg,rgba(255,255,255,.3),rgba(255,255,255,0) 52%),linear-gradient(135deg,var(--navy-2),var(--royal))!important;filter:none;}
[class*="st-key-fc-"] .stButton button:hover p{color:#fff!important;}

[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]>div{
  border-radius:13px!important;background:#f6f9ff!important;border-color:var(--line)!important;}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within{border-color:var(--royal)!important;box-shadow:0 0 0 3px rgba(31,70,168,.15);}
[data-baseweb="tab-list"]{gap:8px;background:#e7eefa;padding:6px;border-radius:16px;width:fit-content;}
button[data-baseweb="tab"]{border-radius:12px;padding:8px 20px;height:auto;font-weight:700;}
button[data-baseweb="tab"][aria-selected="true"]{background:#fff;color:var(--navy);box-shadow:0 8px 18px -10px rgba(7,26,61,.5);}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none;}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden;border:1px solid var(--line);}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:14px 18px;border-radius:16px;}
[data-testid="stAlert"]{border-radius:15px;}
[data-testid="stExpander"]{border-radius:16px;border:1px solid var(--line);background:#fff;}
hr{border-color:#dbe4f3!important;}

/* ---------- Tool pages (inside the 6 features) ---------- */
.tool-banner{display:flex;align-items:center;gap:16px;padding:18px 24px;border-radius:24px;margin:6px 0 18px;position:relative;overflow:hidden;
  background:linear-gradient(120deg,var(--tb1),var(--tb2));border:1px solid rgba(255,255,255,.9);
  box-shadow:inset 0 1px 0 #fff,0 22px 44px -28px rgba(7,26,61,.55);}
.tool-banner::after{content:"";position:absolute;right:-40px;top:-70px;width:220px;height:220px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,255,255,.75),transparent 70%);}
.tb-icon{width:60px;height:60px;flex:none;border-radius:19px;display:grid;place-items:center;font-size:29px;background:#fff;
  box-shadow:0 12px 22px -10px rgba(7,26,61,.55);}
.tb-title{font-family:'Fraunces',Georgia,serif;font-size:27px;font-weight:700;color:var(--navy);line-height:1.15;}
.tb-desc{color:#475569;font-size:14.5px;margin-top:3px;}
.tb-blue{--tb1:#d9e6ff;--tb2:#f4f8ff}.tb-gold{--tb1:#ffeec8;--tb2:#fffaf0}.tb-brick{--tb1:#ffdccd;--tb2:#fff6f2}
.tb-green{--tb1:#cff3e0;--tb2:#f2fcf7}.tb-violet{--tb1:#e3dbff;--tb2:#f8f5ff}.tb-teal{--tb1:#c9f0f4;--tb2:#f1fcfd}

[data-testid="stForm"]{position:relative;overflow:hidden;border:1px solid rgba(255,255,255,.9);border-radius:22px;padding:22px 24px;
  background:linear-gradient(160deg,rgba(255,255,255,.98),rgba(236,243,255,.85));
  box-shadow:inset 0 1px 0 #fff,0 22px 44px -30px rgba(31,70,168,.55);}
[data-testid="stForm"]::before{content:"";position:absolute;inset:0 0 auto 0;height:4px;background:linear-gradient(90deg,var(--royal),var(--sky),var(--gold));}
.st-key-login-card [data-testid="stForm"],.st-key-pw-card [data-testid="stForm"]{box-shadow:none;overflow:visible;}
.st-key-login-card [data-testid="stForm"]::before{display:none;}
[data-testid="stFileUploaderDropzone"]{border:2px dashed #aac4f3;border-radius:18px;background:linear-gradient(160deg,#f8fbff,#e9f1ff);}
[data-testid="stWidgetLabel"] p{font-weight:700;color:var(--navy);}
[data-testid="stMarkdownContainer"] h2{font-size:23px;margin:18px 0 8px;padding-left:12px;border-left:5px solid var(--royal);}
[data-testid="stMarkdownContainer"] h3{font-size:19px;margin:14px 0 6px;color:var(--royal);}
[data-testid="stMarkdownContainer"] ul li::marker{color:var(--brick);}
[data-testid="stMetric"]{position:relative;overflow:hidden;border-radius:18px;background:linear-gradient(150deg,#fff,#eef4ff);
  box-shadow:0 16px 32px -24px rgba(31,70,168,.6);}
[data-testid="stMetric"]::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:linear-gradient(180deg,var(--sky),var(--royal));}
[data-testid="stMetricValue"]{color:var(--royal);font-family:'Fraunces',Georgia,serif;}

/* ---------- Result tables (GPA analyzer) ---------- */
.gt-wrap{border-radius:20px;overflow:hidden;overflow-x:auto;background:#fff;border:1px solid var(--line);
  box-shadow:0 22px 44px -32px rgba(31,70,168,.65);margin:8px 0 14px;}
table.gt{width:100%;border-collapse:collapse;font-size:14px;}
table.gt th{background:#17408f;color:#fff;text-transform:uppercase;font-size:11.5px;
  letter-spacing:.1em;padding:14px 16px;text-align:left;font-weight:800;}
table.gt td{padding:13px 16px;border-top:1px solid #eef2f9;vertical-align:middle;color:var(--ink);}
table.gt tr:nth-child(even) td{background:#f7faff;}
table.gt tr:hover td{background:#eaf1ff;}
table.gt td.sub{font-weight:800;color:var(--navy);}
.gchip{display:inline-flex;gap:8px;align-items:center;padding:5px 12px;border-radius:999px;font-weight:700;font-size:12.5px;border:1.5px solid;white-space:nowrap;}
.gchip b{font-size:14px;}
.ga{color:#047857;background:#e3f8ee;border-color:#a7ebcb}.gb{color:#0f766e;background:#def7f4;border-color:#9fe3da}
.gc{color:#1d4ed8;background:#e5eeff;border-color:#b6ccfb}.gd{color:#b45309;background:#fff3d6;border-color:#f5d48a}
.gf{color:#be123c;background:#ffe4ea;border-color:#fbb6c4}
.gpa{display:flex;align-items:center;gap:10px;min-width:160px;}
.gpa span{font-family:'Fraunces',Georgia,serif;font-weight:700;font-size:19px;color:var(--navy);width:46px;}
.gbar{flex:1;height:8px;border-radius:8px;background:#e6edf9;overflow:hidden;}
.gbar i{display:block;height:100%;border-radius:8px;}
.gt-hi{background:linear-gradient(90deg,#34d399,#059669)}.gt-mid{background:linear-gradient(90deg,#fbbf24,#f59e0b)}.gt-lo{background:linear-gradient(90deg,#fb7185,#e11d48)}

/* ---------- Tool pages v2: richer look for forms, tabs, alerts, expanders ---------- */
hr{border:0!important;height:2px;background:linear-gradient(90deg,transparent,#c3d4f6,transparent)!important;margin:1.4rem 0!important;}
[data-testid="stTextArea"] textarea{min-height:120px;padding:14px 16px;line-height:1.6;font-size:15px;}
[data-baseweb="select"]>div{min-height:46px;}
[data-testid="stNumberInput"] button{background:#eaf1ff!important;color:var(--royal)!important;border-radius:10px!important;}
[data-testid="stRadio"] [role="radiogroup"]{gap:8px;flex-wrap:wrap;}
[data-testid="stRadio"] [role="radiogroup"] label{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:8px 16px;
  cursor:pointer;transition:all .2s ease;box-shadow:0 8px 16px -14px rgba(7,26,61,.6);}
[data-testid="stRadio"] [role="radiogroup"] label:hover{border-color:var(--sky);transform:translateY(-1px);}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(135deg,#e3ecff,#fff);border-color:var(--royal);
  box-shadow:0 10px 20px -14px var(--royal);}
[data-testid="stCheckbox"] label{font-weight:600;}
[data-testid="stSlider"] [role="slider"]{background:var(--royal)!important;box-shadow:0 0 0 6px rgba(31,70,168,.18);}
[data-testid="stAlert"]{border:0!important;border-left:5px solid var(--sky)!important;border-radius:16px!important;
  box-shadow:0 16px 30px -24px rgba(7,26,61,.55);background:linear-gradient(120deg,#f3f7ff,#fff)!important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]){border-left-color:#10b981!important;background:linear-gradient(120deg,#ecfdf5,#fff)!important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]){border-left-color:#f59e0b!important;background:linear-gradient(120deg,#fffbeb,#fff)!important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]){border-left-color:#e11d48!important;background:linear-gradient(120deg,#fff1f2,#fff)!important;}
[data-testid="stExpander"]{border-radius:18px!important;border:1px solid var(--line)!important;overflow:hidden;
  background:linear-gradient(160deg,#fff,#f6f9ff);box-shadow:0 14px 30px -26px rgba(31,70,168,.6);}
[data-testid="stExpander"] summary{font-weight:700;color:var(--navy);padding:12px 16px;}
[data-testid="stExpander"] summary:hover{background:#eaf1ff;}
[data-testid="stTabs"] [data-baseweb="tab-list"]{box-shadow:inset 0 0 0 1px #d6e2f8;}
[data-testid="stDownloadButton"] button{border-radius:14px!important;font-weight:700!important;color:#fff!important;border:0!important;
  background-image:linear-gradient(180deg,rgba(255,255,255,.32),rgba(255,255,255,0) 52%),linear-gradient(135deg,#059669,#10b981)!important;}
[data-testid="stCaptionContainer"]{color:var(--muted);}
[data-testid="stSpinner"]{color:var(--royal);}
[data-testid="stDataFrame"],[data-testid="stDataEditor"]{box-shadow:0 18px 36px -28px rgba(31,70,168,.6);border-radius:18px;}
[data-testid="stMarkdownContainer"] blockquote{border-left:4px solid var(--gold);background:#fffaf0;border-radius:0 14px 14px 0;padding:8px 16px;}
[data-testid="stMarkdownContainer"] code{background:#eaf1ff;color:#1d3a8a;border-radius:6px;padding:1px 6px;}
.block-container [data-testid="stSubheader"] h3,.block-container h3{color:var(--navy);}

/* ---------- Wide login card ---------- */
.st-key-login-card{padding:30px 38px!important;}
.login-brand{display:flex;gap:18px;align-items:center;height:100%;padding-top:6px;}
.login-logo{width:92px;height:96px;flex:none;background-size:contain;background-repeat:no-repeat;background-position:center;
  filter:drop-shadow(0 12px 18px rgba(7,26,61,.45));}
.st-key-login-card [data-testid="stFormSubmitButton"] button{padding:.85rem 1rem!important;font-size:16px!important;}
.st-key-login-card [data-baseweb="input"]{min-height:50px;}

/* ---------- Sidebar: green sliding "Signed in" pill ---------- */
.sb-session{position:relative;overflow:hidden;display:flex;align-items:center;gap:10px;padding:12px 16px;margin:14px 0 4px;border-radius:15px;
  font-weight:800;font-size:13.5px;letter-spacing:.02em;
  background:linear-gradient(135deg,#0b8f5f,#14b887);box-shadow:0 16px 26px -16px rgba(20,184,135,.95),inset 0 1px 0 rgba(255,255,255,.45);}
.sb-session .dot{width:10px;height:10px;border-radius:50%;background:#fff;flex:none;animation:dotpulse 1.8s infinite;}
@keyframes dotpulse{0%{box-shadow:0 0 0 0 rgba(255,255,255,.75)}70%{box-shadow:0 0 0 9px rgba(255,255,255,0)}100%{box-shadow:0 0 0 0 rgba(255,255,255,0)}}
.sb-slide{position:absolute;top:0;left:-60%;width:45%;height:100%;pointer-events:none;
  background:linear-gradient(100deg,transparent,rgba(255,255,255,.5),transparent);transform:skewX(-20deg);animation:slideshine 2.8s ease-in-out infinite;}
@keyframes slideshine{0%{left:-60%}60%,100%{left:135%}}

/* ---------- GPA analyzer: subject rows ---------- */
.st-key-perf-head{border-radius:18px;padding:12px 18px;margin-bottom:10px;
  background:linear-gradient(120deg,#0f2f6b,#2447b8 55%,#6d3fd9);box-shadow:0 20px 34px -22px rgba(36,71,184,.9),inset 0 1px 0 rgba(255,255,255,.25);}
.ph{color:#fff;font-weight:800;font-size:11.5px;letter-spacing:.1em;text-transform:uppercase;padding:6px 0;}
[class*="st-key-perfrow-"]{border-radius:18px;padding:12px 18px 6px;margin-bottom:8px;border-left:5px solid var(--sky);
  background:linear-gradient(150deg,#fff,#eef4ff);box-shadow:0 16px 30px -24px rgba(31,70,168,.7),inset 0 1px 0 #fff;transition:all .2s ease;}
[class*="st-key-perfrow-"]:hover{transform:translateY(-2px);border-left-color:var(--gold);box-shadow:0 22px 36px -24px rgba(31,70,168,.8);}
[class*="st-key-perfrow-"] [data-testid="stNumberInput"] input{font-weight:700;}
[class*="st-key-perfrow-"] .stButton button{background-image:none!important;background:#ffe4ea!important;color:#be123c!important;
  border:1px solid #fbb6c4!important;box-shadow:none;padding:.45rem .6rem!important;}
[class*="st-key-perfrow-"] .stButton button p{color:#be123c!important;}
.st-key-pf_add button{background-image:linear-gradient(180deg,rgba(255,255,255,.3),rgba(255,255,255,0) 52%),linear-gradient(135deg,#059669,#10b981)!important;}

/* ============ DESIGN IDEA: ivory + navy + brick red + silver ============ */
.tint-pink{background:linear-gradient(135deg,#fde4f1,#f8b6d8);}
.tb-pink{--tb1:#fbd5ea;--tb2:#fff3f9;}

/* ---- login page ---- */
.login-nav{display:flex;align-items:center;gap:14px;padding:4px 2px 14px;}
.ln-logo{width:46px;height:48px;flex:none;background-size:contain;background-repeat:no-repeat;background-position:center;filter:drop-shadow(0 6px 8px rgba(15,35,71,.35));}
.login-nav b{font:700 19px 'Fraunces',Georgia,serif;color:var(--navy);}
.login-nav small{display:block;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-top:2px;}
.ln-links{margin-left:auto;display:flex;gap:26px;}
.ln-links a{font-weight:600;font-size:14px;color:var(--navy)!important;text-decoration:none!important;border-bottom:2px solid var(--silver);padding-bottom:3px;}
.login-eb{display:inline-flex;gap:10px;align-items:center;font-size:12px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:var(--brick);margin-top:18px;}
.login-eb i{width:34px;height:2px;background:var(--brick);display:block;}
.login-h1{font:700 clamp(38px,4.4vw,58px)/1.06 'Fraunces',Georgia,serif;color:var(--navy);margin:16px 0 16px;letter-spacing:-.01em;}
.login-h1 em{font-style:italic;color:var(--royal);background:linear-gradient(transparent 68%,rgba(180,83,46,.28) 68%);padding:0 2px;}
.login-lead{font-size:17px;line-height:1.6;color:var(--muted);max-width:540px;margin-bottom:8px;}
.st-key-login-card{padding:26px 28px 20px!important;margin-top:10px;}
.st-key-login-card::before{content:"";position:absolute;left:28px;right:28px;top:0;height:4px;border-radius:0 0 6px 6px;
  background:linear-gradient(90deg,var(--royal),var(--silver),var(--brick));}
.login-title{font:700 24px 'Fraunces',Georgia,serif;color:var(--navy);margin-bottom:2px;}
.login-desc{color:var(--muted);font-size:14px;margin-bottom:10px;}
.login-hint{font-size:12.5px;color:var(--muted);margin-top:8px;}
.arch-wrap{position:relative;height:720px;max-width:520px;margin-left:auto;}
.arch{position:absolute;inset:0 0 auto 0;height:700px;border-radius:260px 260px 28px 28px;border:8px solid #fff;
  background-size:cover;background-position:46% center;background-repeat:no-repeat;box-shadow:0 40px 70px -34px rgba(15,35,71,.6);overflow:hidden;}
.arch::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,35,71,0) 50%,rgba(15,35,71,.45));}
.arch-ring{position:absolute;left:24px;right:-26px;top:50px;height:670px;border-radius:280px 280px 40px 40px;border:2px solid var(--silver);opacity:.8;}
.arch-badge{position:absolute;right:34px;top:28px;width:112px;height:116px;background-size:contain;background-repeat:no-repeat;background-position:center;
  filter:drop-shadow(0 14px 18px rgba(0,0,0,.45));z-index:3;}
.achip{position:absolute;z-index:3;display:flex;gap:12px;align-items:center;background:rgba(255,255,255,.93);backdrop-filter:blur(8px);border:1px solid #fff;
  border-radius:16px;padding:11px 16px;font-weight:700;font-size:14px;color:var(--navy);box-shadow:0 18px 30px -18px rgba(15,35,71,.6);}
.achip i{font-style:normal;width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font-size:19px;}
.achip small{display:block;font-weight:500;color:var(--muted);font-size:12px;}
.achip.c1{left:-40px;top:190px}.achip.c2{right:-8px;top:420px}.achip.c3{left:14px;bottom:60px}

/* ---- logged-in: greeting, ask card, panels ---- */
.greet h1{font:700 30px 'Fraunces',Georgia,serif;color:var(--navy);margin:0;line-height:1.2;}
.greet-sub{color:var(--muted);font-size:13.5px;margin-top:3px;}
.st-key-pw_toggle button{background:#fff!important;background-image:none!important;color:var(--navy)!important;border:1px solid #e5dccd!important;
  box-shadow:0 10px 18px -14px rgba(15,35,71,.5)!important;}
.st-key-pw_toggle button p{color:var(--navy)!important;}
.st-key-ask-card{border-radius:26px;padding:24px 26px 18px;color:#fff;position:relative;overflow:hidden;background:#102a5c;
  box-shadow:0 30px 50px -30px rgba(15,35,71,.7);margin-bottom:6px;}
.ask-eb{font-size:11.5px;letter-spacing:.2em;font-weight:800;color:#bcd0ff;}
.ask-title{font:700 27px 'Fraunces',Georgia,serif;margin:6px 0 16px;color:#fff;}
.st-key-ask-card [data-testid="stChatInput"]{background:#fff;border:0;border-radius:18px;box-shadow:0 20px 30px -18px rgba(0,0,0,.6);}
.st-key-ask-card [data-testid="stChatInput"] textarea{color:#13213f!important;}
.st-key-ask-card .stButton button{background:rgba(255,255,255,.14)!important;background-image:none!important;border:1px solid rgba(255,255,255,.3)!important;
  border-radius:999px!important;box-shadow:none!important;font-weight:600!important;font-size:13px!important;padding:.4rem .6rem!important;}
.st-key-ask-card .stButton button p{color:#fff!important;}
.st-key-ask-card .stButton button:hover{background:rgba(255,255,255,.26)!important;}
.st-key-ask-card .doc-chip{background:#e6eeff;}
.st-key-convo-card{background:#fff;border:1px solid #eadfce;border-radius:22px;padding:18px 20px;margin:14px 0 4px;box-shadow:0 24px 40px -32px rgba(15,35,71,.5);}
.kit-title{font:700 21px 'Fraunces',Georgia,serif;color:var(--navy);margin:18px 0 12px;}
.panel{background:#fff;border:1px solid #eadfce;border-radius:22px;padding:18px;margin-bottom:12px;box-shadow:0 24px 40px -32px rgba(15,35,71,.5);}
.panel h4{font:800 11.5px 'Plus Jakarta Sans',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--brick);margin:0 0 12px;}
.rc{display:flex;gap:10px;padding:10px;border-radius:12px;align-items:flex-start;}
.rc:nth-child(even){background:#f6f8fd;}
.rc i{font-style:normal;width:30px;height:30px;border-radius:10px;background:#e3ecff;display:grid;place-items:center;font-size:14px;flex:none;}
.rc b{display:block;font-size:13.5px;color:var(--navy);}.rc small{color:var(--muted);font-size:12px;}
.rc-empty{color:var(--muted);font-size:13.5px;padding:6px 4px;}
.panel.tip{background:linear-gradient(135deg,#fde9df,#fff6f0);border-color:#f3cdb9;}
.panel.tip p{font-size:13.5px;line-height:1.55;color:#6a3a25;margin:0;}
.st-key-view_hist button{background:#fff!important;background-image:none!important;color:var(--royal)!important;border:1px solid #cfdcf7!important;box-shadow:none!important;}
.st-key-view_hist button p{color:var(--royal)!important;}

/* ---- tool cards: coloured left bar, soft icon, link-style "Open" ---- */
.st-key-fc-quiz{--c:#1f46a8}.st-key-fc-dslab{--c:#6d3fd9}.st-key-fc-performance{--c:#b4532e}
.st-key-fc-notes{--c:#0f9d6a}.st-key-fc-research{--c:#0e7490}.st-key-fc-scholarship{--c:#be185d}
[class*="st-key-fc-"]{padding:18px 18px 8px!important;border-radius:20px!important;}
[class*="st-key-fc-"] .stButton button{background:transparent!important;background-image:none!important;border:0!important;box-shadow:none!important;
  color:var(--c)!important;justify-content:flex-start;padding:2px 0 0!important;font-weight:800!important;}
[class*="st-key-fc-"] .stButton button p{color:var(--c)!important;}
[class*="st-key-fc-"] .stButton button:hover{background:transparent!important;background-image:none!important;transform:translateX(4px);filter:none;}
[class*="st-key-fc-"] .stButton button:hover p{color:var(--c)!important;}
.fcard-icon{width:46px!important;height:46px!important;border-radius:14px!important;font-size:22px!important;margin-bottom:10px!important;}
.fcard-title{font-size:18px!important;}
.fcard-desc{min-height:38px!important;font-size:13px!important;}
[data-testid="stSidebar"] .st-key-logout_btn button{background:transparent!important;background-image:none!important;border:1px solid rgba(255,255,255,.3)!important;}

@media(max-width:900px){.arch-wrap{display:none}.login-nav .ln-links{display:none}}

/* ---------- Footer ---------- */
.site-footer{margin-top:38px;border-radius:24px;padding:20px 28px;color:#dbe6fb;display:flex;align-items:center;gap:16px;flex-wrap:wrap;
  background:linear-gradient(120deg,var(--navy),var(--navy-2));box-shadow:inset 0 1px 0 rgba(255,255,255,.18);}
.footer-logo{width:44px;height:46px;flex:none;background-size:contain;background-repeat:no-repeat;background-position:center;}
.footer-main{font-weight:700;color:#fff;}
.footer-sub{font-size:13px;color:#a9bde3;}
.footer-right{margin-left:auto;font-family:'Fraunces',Georgia,serif;font-style:italic;color:var(--gold);}

@media(max-width:768px){
  .hero{padding:26px;min-height:240px;}
  .hero-logo{width:96px;height:100px;}
  .stat-grid{grid-template-columns:1fr;}
  .login-title{font-size:27px;}
  .footer-right{margin-left:0;}
}
"""

st.html("<style>" + THEME_CSS + "</style>")

# ---------------- Sidebar ----------------
if not campus_image or not logo_original:
    missing = [n for n, ok in (("logo", logo_original), ("campus", campus_image)) if not ok]
    st.warning(
        "Image not found: " + ", ".join(missing) + ". Put the picture files inside "
        f"this folder: {ASSETS}"
    )

# [NEW] Sidebar only after login. It has the logo, the GREEN "Signed in · roll number" pill,
# the menu, Admissions / CMS links and the Logout button. On the login page it is hidden.
if st.session_state.user_id:
    session_pill = (
        '<div class="sb-session"><span class="sb-slide"></span><span class="dot"></span>'
        f'<span>Signed in · {html_lib.escape(str(st.session_state.user_id))}</span></div>'
    )
    with st.sidebar:
        st.html(f"""
        <div class="sb-logo" style="{logo_bg}"></div>
        <div class="sb-title">University of Rasul</div>
        <div class="sb-sub">Mandi Bahauddin</div>
        {session_pill}
        """)
        if st.session_state.user_role == "student":
            st.html('<div class="sb-label" style="margin-top:14px">Menu</div>')
            on_history_side = st.session_state.show_history
            st.button("🏠  Home", key="nav_home", use_container_width=True,
                      type="secondary" if on_history_side else "primary", on_click=go_home)
            st.button("🕘  Chat History", key="nav_history", use_container_width=True,
                      type="primary" if on_history_side else "secondary", on_click=go_history)
        st.html("""
        <div class="sb-divider"></div>
        <a class="sb-link" href="https://uorm.edu.pk/" target="_blank"><span class="sb-ico">🎓</span><span>Admissions</span><span class="sb-arrow">↗</span></a>
        <a class="sb-link" href="https://cms.uorm.edu.pk/" target="_blank"><span class="sb-ico">💻</span><span>CMS Portal</span><span class="sb-arrow">↗</span></a>
        <div class="sb-divider"></div>
        """)
        st.button("Logout", key="logout_btn", use_container_width=True, on_click=do_logout)
        st.html('<div class="sb-motto">Learn • Grow • Excel</div>')
else:
    st.html("<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl'],[data-testid='collapsedControl']{display:none!important}</style>")


# [FIXED] Change-password popup (st.dialog). Used by the top bar for students and admins.
@st.dialog("🔑 Change Password")
def password_dialog(user_id, role):
    with st.form("change_password_form"):
        old_pw = st.text_input("Current Password", type="password")
        new_pw = st.text_input("New Password", type="password", help="At least 8 characters")
        confirm_pw = st.text_input("Confirm New Password", type="password")
        save_pw = st.form_submit_button("Save New Password", use_container_width=True)
    if not save_pw:
        return
    current_hash = (
        st.session_state.student_passwords.get(user_id)
        if role == "student"
        else st.session_state.admins.get(user_id, {}).get("password")
    )
    if not current_hash or not verify_password(old_pw, current_hash):
        st.error("Current password is incorrect.")
    elif len(new_pw) < 8:
        st.error("New password must contain at least 8 characters.")
    elif new_pw != confirm_pw:
        st.error("New passwords do not match.")
    elif new_pw == old_pw:
        st.error("New password must be different from current password.")
    else:
        new_hash = hash_password(new_pw)
        try:
            if role == "student":
                save_student_password(user_id, new_hash)
                st.session_state.student_passwords[user_id] = new_hash
            else:
                save_admin_password(user_id, new_hash)
                st.session_state.admins[user_id]["password"] = new_hash
            st.session_state.pw_notice = "Password changed successfully."
            st.rerun()          # closes the popup; the message appears as a toast
        except Exception as error:
            st.error(f"Password update failed: {error}")


# ============================================================
# 7. LOGIN  --  [NEW] banner only at the top of this page
# ============================================================

if st.session_state.user_id is None:
    # [NEW] login page, built like the design idea: slim top bar, big headline,
    # wide login card on the left and the campus picture in an arch on the right.
    st.html(f"""
    <div class="login-nav">
      <div class="ln-logo" style="{logo_bg}"></div>
      <div><b>Helpdesk AI</b><small>University of Rasul</small></div>
      <div class="ln-links">
        <a href="https://uorm.edu.pk/" target="_blank">Admissions ↗</a>
        <a href="https://cms.uorm.edu.pk/" target="_blank">CMS Portal ↗</a>
      </div>
    </div>
    """)
    login_left, login_right = st.columns([1.05, 0.95], gap="large")

    with login_left:
        st.html("""
        <div class="login-eb"><i></i>Since 1912 · Mandi Bahauddin</div>
        <div class="login-h1">Every campus question, <em>answered</em> in seconds.</div>
        <div class="login-lead">Admissions, fees, exams, results and study help — one friendly assistant for every student of the University of Rasul.</div>
        """)
        with card("login-card"):
            st.html("""
            <div class="login-title">Welcome back</div>
            <div class="login-desc">Sign in with your university ID to continue.</div>
            """)
            with st.form("login_form"):
                id_col, pw_col = st.columns(2)
                with id_col:
                    login_id = st.text_input("University ID", placeholder="e.g. 2023-CS-014")
                with pw_col:
                    password = st.text_input("Password", type="password", placeholder="Your password")
                login_button = st.form_submit_button("Login  →", use_container_width=True)
            if login_button:
                try:
                    fresh_students, fresh_passwords = load_students_from_db()
                    fresh_admins = load_admins_from_db()
                    entered_id = login_id.strip().upper()
                    if entered_id in fresh_students:
                        if verify_password(password, fresh_passwords[entered_id]):
                            st.session_state.user_id = entered_id
                            st.session_state.user_name = fresh_students[entered_id]
                            st.session_state.user_role = "student"
                            # [NEW] chat starts clean; old chats are saved in MySQL and
                            # are shown only on the "Chat History" page.
                            st.session_state.messages = []
                            st.session_state.active_feature = None
                            st.session_state.show_history = False
                            st.rerun()
                        else:
                            st.error("Incorrect password.")
                    elif entered_id in fresh_admins:
                        if verify_password(password, fresh_admins[entered_id]["password"]):
                            st.session_state.user_id = entered_id
                            st.session_state.user_name = fresh_admins[entered_id]["name"]
                            st.session_state.user_role = "admin"
                            st.session_state.messages = []
                            st.rerun()
                        else:
                            st.error("Incorrect admin password.")
                    else:
                        st.error("ID not found. Please check your ID.")
                except Exception as error:
                    st.error(f"Login error: {error}")
            st.html('<div class="login-hint">New student? Your first password is <b>12345</b> — change it after signing in.</div>')

    with login_right:
        st.html(f"""
        <div class="arch-wrap">
          <div class="arch-ring"></div>
          <div class="arch" style="{campus_bg}"></div>
          <div class="arch-badge" style="{logo_bg}"></div>
          <div class="achip c1"><i style="background:#e3ecff">💬</i><div>Ask anything<small>Chat, type or speak</small></div></div>
          <div class="achip c2"><i style="background:#fde8df">🧩</i><div>Visual Lab<small>Animated algorithms</small></div></div>
          <div class="achip c3"><i style="background:#e1f5ea">📊</i><div>GPA Analyzer<small>Official grading scale</small></div></div>
        </div>
        """)



# ============================================================
# 8. LOGGED-IN TOP BAR AND PASSWORD CHANGE
#    [NEW] logo + name (no initials circle), no big banner
# ============================================================

else:
    user_id = st.session_state.user_id
    user_name = st.session_state.user_name
    role = st.session_state.user_role

    safe_name = html_lib.escape(str(user_name or ""))
    safe_id = html_lib.escape(str(user_id or ""))
    role_label = "Student" if role == "student" else "Admin"

    # [NEW] greeting like the design idea: "Good afternoon, <first name>" + today's date
    hour_now = datetime.now().hour
    greeting = "Good morning" if hour_now < 12 else ("Good afternoon" if hour_now < 17 else "Good evening")
    first_name = safe_name.split(" ")[0] if safe_name else ""
    today_text = datetime.now().strftime("%A, %d %B")
    sub_line = "What do you need help with today?" if role == "student" else "Manage students, FAQs and records."

    if role == "student" and campus_small:
        # campus picture behind the Ask card
        st.html("<style>.st-key-ask-card{background-image:linear-gradient(110deg,rgba(11,27,61,.96) 0%,rgba(16,42,92,.9) 55%,rgba(16,42,92,.58) 100%),url(data:image/jpeg;base64,"
                + campus_small + ");background-size:cover;background-position:60% center;}</style>")

    greet_col, pw_col = st.columns([5, 1.5])
    with greet_col:
        st.html(f"""
        <div class="greet">
          <h1>{greeting}, {first_name}</h1>
          <div class="greet-sub">{today_text} · {sub_line}</div>
        </div>
        """)
    with pw_col:
        # [FIXED] opens a real popup window instead of a form hidden at the top of the page
        if st.button("🔑 Change password", key="pw_toggle", use_container_width=True):
            password_dialog(user_id, role)

    # message shown after the popup closes (st.success inside the popup vanished on rerun)
    if st.session_state.get("pw_notice"):
        st.toast(st.session_state.pop("pw_notice"), icon="✅")


# ============================================================
# 9. STUDENT DASHBOARD AND FEATURES
#    [NEW] Home shows the 6 tool cards. Clicking a card opens that tool on
#    its OWN PAGE (the cards and chat are hidden, a "Back" button returns Home).
# ============================================================

features = [
    ("quiz", "📝", "Personal Quiz Generator", "Create practice questions from your study material.", "tint-blue"),
    ("dslab", "🧩", "Visual Lab", "Animated data structures, algorithms, AI search and cryptography.", "tint-violet"),
    ("performance", "📊", "Academic Performance Analyzer", "Calculate GPA estimates and review marks.", "tint-brick"),
    ("notes", "📚", "Notes Summarizer", "Summarize your notes or an attached file.", "tint-green"),
    ("research", "🔎", "Research Paper Explorer", "Search freely accessible academic research.", "tint-teal"),
    ("scholarship", "🎓", "Scholarship Finder", "Explore scholarship guidance and eligibility.", "tint-pink")
]

is_student = bool(st.session_state.user_id) and st.session_state.user_role == "student"
in_history = is_student and st.session_state.show_history
active = None if in_history else st.session_state.active_feature
on_home = is_student and not in_history and not active

if on_home:
    # ---- HOME PAGE (design idea): big "Ask" card, conversation, tool cards | recent chats ----
    main_col, side_col = st.columns([2.35, 1], gap="large")

    with main_col:
        with card("ask-card"):
            st.html("""
            <div class="ask-eb">HELPDESK AI</div>
            <div class="ask-title">Ask about admissions, fees, exams or CMS</div>
            """)
            # chip showing the attached file (it is used for the following questions)
            if st.session_state.chat_doc:
                chip_col, remove_col, _chip_space = st.columns([4, 1.6, 3])
                with chip_col:
                    st.html(f'<div class="doc-chip">📎 {html_lib.escape(st.session_state.chat_doc["name"])}</div>')
                with remove_col:
                    st.button("✕ Remove", key="remove_doc", use_container_width=True, on_click=remove_chat_doc)

            # [NEW] ONE input bar: type, press ＋ to attach a file, press the mic to speak.
            # (Needs Streamlit 1.52+. On older versions it falls back to a plain text box.)
            CHAT_HINT = "Ask anything about admissions, fees, exams, CMS, or campus..."
            CHAT_FILES = ["pdf", "docx", "xlsx", "csv", "pptx", "txt", "png", "jpg", "jpeg", "webp"]
            try:
                chat_value = st.chat_input(CHAT_HINT, accept_file=True, file_type=CHAT_FILES, accept_audio=True)
            except TypeError:
                try:
                    chat_value = st.chat_input(CHAT_HINT, accept_file=True, file_type=CHAT_FILES)
                except TypeError:
                    chat_value = st.chat_input(CHAT_HINT)

            if chat_value is not None:
                if isinstance(chat_value, str):
                    typed_text, picked_files, picked_audio = chat_value, [], None
                else:
                    typed_text = (getattr(chat_value, "text", "") or "").strip()
                    picked_files = list(getattr(chat_value, "files", None) or [])
                    picked_audio = getattr(chat_value, "audio", None)

                question = typed_text
                attach_ok = False

                # ---- voice: speech -> text (language is detected automatically) ----
                if picked_audio is not None:
                    with st.spinner("Listening..."):
                        try:
                            spoken_text = transcribe_voice(picked_audio.getvalue())
                            question = (question + " " + spoken_text).strip()
                        except Exception as error:
                            st.warning(f"Could not understand the voice: {error}")

                # ---- file: read it and keep it for the questions that follow ----
                if picked_files:
                    picked = picked_files[0]
                    with st.spinner("Reading file..."):
                        doc_text, doc_error = extract_file_text(picked)
                    if doc_text:
                        st.session_state.chat_doc = {
                            "name": picked.name, "text": doc_text, "sig": f"{picked.name}-{picked.size}"
                        }
                        attach_ok = True
                    else:
                        st.warning(doc_error)

                if question:
                    with st.spinner("Thinking..."):
                        process_question(question)
                    st.rerun()
                elif attach_ok:
                    st.rerun()   # shows the 📎 file chip; now the student can ask about the file

            suggestions = ["How do I get my fee challan?", "When do exams start?", "Admission last date"]
            for sugg_col, sugg_text in zip(st.columns(len(suggestions)), suggestions):
                with sugg_col:
                    st.button(sugg_text, key=f"sugg_{suggestions.index(sugg_text)}",
                              use_container_width=True, on_click=ask_suggestion, args=(sugg_text,))

        if st.session_state.messages or st.session_state.chat_save_error:
            with card("convo-card"):
                st.html('<div class="kit-title" style="margin-top:0">Conversation</div>')
                for message in st.session_state.messages:
                    with st.chat_message(message["role"]):
                        st.markdown(message["content"])
                if st.session_state.chat_save_error:
                    st.error("The answer was generated, but chat history could not be saved.")
                    st.caption(st.session_state.chat_save_error)

        st.html('<div class="kit-title">Your study toolkit</div>')
        row_a = st.columns(3, gap="medium")
        row_b = st.columns(3, gap="medium")
        for i, item in enumerate(features):
            target_col = row_a[i] if i < 3 else row_b[i - 3]
            key, icon, title, desc, tint = item
            with target_col:
                with card(f"fc-{key}"):
                    st.html(f"""
                    <div class="fcard-icon {tint}">{icon}</div>
                    <div class="fcard-title">{title}</div>
                    <div class="fcard-desc">{desc}</div>
                    """)
                    st.button("Open  →", key=f"feature_{key}", use_container_width=True,
                              on_click=open_feature, args=(key,))

    with side_col:
        recent_html = ""
        for recent_q, recent_a in get_recent_chats():
            q_short = recent_q.replace("\n", " ").strip()
            q_short = html_lib.escape(q_short[:36] + ("…" if len(q_short) > 36 else ""))
            a_plain = re.sub(r"[*_#>`]", "", recent_a.split("\n")[0]).strip()
            a_short = html_lib.escape(a_plain[:46] + ("…" if len(a_plain) > 46 else ""))
            recent_html += f'<div class="rc"><i>💬</i><div><b>{q_short}</b><small>{a_short}</small></div></div>'
        if not recent_html:
            recent_html = '<div class="rc-empty">Your questions will appear here.</div>'
        st.html(f'<div class="panel"><h4>Recent chats</h4>{recent_html}</div>')
        st.button("View all history →", key="view_hist", use_container_width=True, on_click=go_history)
        st.html("""
        <div class="panel tip"><h4>Try this today</h4>
        <p><b>Visual Lab</b> — watch Alpha-Beta pruning cut a branch, or follow S-DES and RSA encrypt a message step by step.</p></div>
        """)

elif is_student and active:
    # ---- FEATURE PAGE: back button + breadcrumb, then the tool below ----
    feature_info = next((f for f in features if f[0] == active), ("", "", "", "", "tint-blue"))
    feature_title, feature_icon, feature_desc, feature_tint = feature_info[2], feature_info[1], feature_info[3], feature_info[4]
    back_col, crumb_col = st.columns([1.3, 6])
    with back_col:
        st.button("← Back", key="back_to_dashboard", use_container_width=True, on_click=go_home)
    with crumb_col:
        st.html(f'<div class="crumb" style="padding-top:8px">Home &nbsp;›&nbsp; <b>{feature_title}</b></div>')
    # [NEW] colourful banner at the top of every tool page
    st.html(f"""
    <div class="tool-banner tb-{feature_tint.replace("tint-", "")}">
      <div class="tb-icon">{feature_icon}</div>
      <div><div class="tb-title">{feature_title}</div><div class="tb-desc">{feature_desc}</div></div>
    </div>
    """)

    # PERSONAL QUIZ GENERATOR
    if active == "quiz":
        st.write("Enter a topic or paste your notes to generate practice MCQs.")
        with st.form("quiz_form"):
            quiz_topic = st.text_input("Subject / Topic", placeholder="e.g. Database Normalization")
            quiz_material = st.text_area("Paste notes or study material (optional)", height=180)
            quiz_count = st.selectbox("Number of MCQs", [5, 10, 15, 20], index=1)
            quiz_level = st.selectbox("Difficulty", ["Easy", "Medium", "Hard", "Mixed"])
            quiz_upload = st.file_uploader(
                "Attach a study file (PDF, Word, PowerPoint or text)",
                type=["pdf", "docx", "pptx", "txt", "png", "jpg", "jpeg"],
                key="quiz_upload"
            )
            make_quiz = st.form_submit_button("Generate Quiz", use_container_width=True)
        # [NEW] read the attached file and use its text as study material
        if make_quiz and quiz_upload is not None and not quiz_material.strip():
            quiz_material, _quiz_file_error = extract_file_text(quiz_upload)
        if make_quiz:
            if not quiz_topic.strip() and not quiz_material.strip() and quiz_upload is None:
                st.warning("Enter a topic, paste notes or attach a file.")
            elif quiz_upload is not None and not quiz_material.strip() and not quiz_topic.strip():
                st.warning("Could not read text from this file. Enter a topic or paste the notes instead.")
            else:
                prompt = f"""
Create {quiz_count} multiple-choice practice questions for a university student.
Topic: {quiz_topic or 'Use the supplied material'}
Difficulty: {quiz_level}
Study material:
{quiz_material}

Rules:
- Give four options (A-D) for each question.
- Clearly mark the correct answer after each question.
- Add a one-sentence explanation.
- Use only the supplied material where material is provided.
- Do not invent facts outside the topic.
- Language: if the subject is Urdu (Urdu language, grammar, literature, poetry,
  or the study material is an Urdu lesson), write the whole quiz in Urdu script.
  For every other subject, write the whole quiz in English, even if the topic
  is typed in Roman Urdu.
"""
                with st.spinner("Preparing your quiz..."):
                    st.session_state.quiz_result = ask_ai(prompt)
        if st.session_state.quiz_result:
            st.markdown("### Your Practice Quiz")
            st.markdown(st.session_state.quiz_result)

    # VISUAL LAB
    # [NEW] Replaces the old Semester Planner. Animated data structures (array, stack, queue,
    # circular queue, 4 linked lists, binary tree, BST) and sorting (bubble, insertion,
    # selection, quick, merge). The animation page lives in ds_visualizer.py.
    elif active == "dslab":
        if get_ds_lab_html is None:
            st.error("ds_visualizer.py was not found. Put it in the same folder as main.py.")
        else:
            components.html(get_ds_lab_html(), height=DS_LAB_HEIGHT, scrolling=True)

    # ACADEMIC PERFORMANCE ANALYZER
    # [NEW] Marks + credit hours -> subject GPA and overall GPA using the official
    # grading policy. Lab subjects: the student enters the TOTAL credit hours (e.g. 3)
    # and ticks "Has Lab"; the app splits it automatically (theory = total - 1, lab = 1).
    elif active == "performance":
        st.write("Add your subjects, marks and credit hours. Press **＋ Add subject** for more rows.")

        # [NEW] Every subject is a coloured row made from normal widgets (a Streamlit table
        # cannot be restyled). "＋ Add subject" adds a row, "✕" removes it.
        PERF_COLS = [2.6, 1.15, 0.8, 1.35, 1.35, 1.35, 1.35, 0.6]
        with card("perf-head"):
            head_cols = st.columns(PERF_COLS)
            for col, label in zip(head_cols, ["Subject", "Credit hrs", "Lab?", "Theory marks", "Theory out of", "Lab marks", "Lab out of", ""]):
                with col:
                    st.html(f'<div class="ph">{label}</div>')

        for row_number, perf_row in enumerate(st.session_state.perf_rows):
            rid = perf_row["id"]
            with card(f"perfrow-{rid}"):
                c = st.columns(PERF_COLS)
                c[0].text_input("Subject", key=f"pf_name_{rid}", placeholder=f"Subject {row_number + 1}", label_visibility="collapsed")
                c[1].number_input("Credit hours", min_value=1, max_value=6, value=3, step=1, key=f"pf_cr_{rid}", label_visibility="collapsed")
                row_has_lab = c[2].checkbox("Has lab", key=f"pf_lab_{rid}", label_visibility="collapsed")
                c[3].number_input("Theory marks", min_value=0.0, value=None, step=0.5, placeholder="0", key=f"pf_to_{rid}", label_visibility="collapsed")
                c[4].number_input("Theory out of", min_value=1.0, value=100.0, step=1.0, key=f"pf_tt_{rid}", label_visibility="collapsed")
                c[5].number_input("Lab marks", min_value=0.0, value=None, step=0.5, placeholder="—", key=f"pf_lo_{rid}", disabled=not row_has_lab, label_visibility="collapsed")
                c[6].number_input("Lab out of", min_value=1.0, value=100.0, step=1.0, key=f"pf_lt_{rid}", disabled=not row_has_lab, label_visibility="collapsed")
                c[7].button("✕", key=f"pf_del_{rid}", help="Remove this subject", on_click=remove_perf_row, args=(rid,))

        add_col, _add_space = st.columns([1.4, 4])
        with add_col:
            st.button("＋ Add subject", key="pf_add", use_container_width=True, on_click=add_perf_row)

        # the calculation below reads these rows as a table
        perf_table = pd.DataFrame(
            [{
                "Subject": st.session_state.get(f"pf_name_{r['id']}", ""),
                "Credit Hours": st.session_state.get(f"pf_cr_{r['id']}", 3),
                "Has Lab": st.session_state.get(f"pf_lab_{r['id']}", False),
                "Theory Obtained": st.session_state.get(f"pf_to_{r['id']}"),
                "Theory Total": st.session_state.get(f"pf_tt_{r['id']}", 100.0),
                "Lab Obtained": st.session_state.get(f"pf_lo_{r['id']}"),
                "Lab Total": st.session_state.get(f"pf_lt_{r['id']}", 100.0),
            } for r in st.session_state.perf_rows],
            columns=["Subject", "Credit Hours", "Has Lab", "Theory Obtained", "Theory Total", "Lab Obtained", "Lab Total"]
        )
        st.caption(
            "Enter the TOTAL credit hours of the subject (theory + lab). Example: Data Structures = 4 "
            "(3 theory + 1 lab), Information Security = 3 (2 theory + 1 lab). Tick \"Lab?\" and the app splits it."
        )

        with st.expander("Add previous CGPA (optional)"):
            prev_col1, prev_col2 = st.columns(2)
            with prev_col1:
                prev_cgpa = st.number_input("Previous CGPA", min_value=0.0, max_value=4.0, value=0.0, step=0.01, key="perf_prev_cgpa")
            with prev_col2:
                prev_credits = st.number_input("Previous total credit hours", min_value=0.0, max_value=300.0, value=0.0, step=1.0, key="perf_prev_credits")

        with st.expander("View grading scale"):
            st.html(grading_scale_html())

        if st.button("Calculate GPA", key="perf_calculate", use_container_width=True, type="primary"):
            result_rows, problems, reminders, failed, table_rows = [], [], [], [], []
            total_points, total_credits, weighted_percent = 0.0, 0.0, 0.0

            for _, row in perf_table.iterrows():
                raw_name = row.get("Subject")
                name = "" if pd.isna(raw_name) else str(raw_name).strip()
                theory_obtained = to_number(row.get("Theory Obtained"))
                if not name and theory_obtained is None:
                    continue                                   # empty row -> ignored
                label = name or "Unnamed subject"

                credit = to_number(row.get("Credit Hours"))
                theory_total = to_number(row.get("Theory Total"), 100.0)
                raw_lab = row.get("Has Lab")
                has_lab = False if pd.isna(raw_lab) else bool(raw_lab)

                if credit is None or credit <= 0:
                    problems.append(f"{label}: enter the credit hours.")
                    continue
                if theory_obtained is None:
                    problems.append(f"{label}: enter the theory marks.")
                    continue
                if theory_total <= 0 or theory_obtained > theory_total:
                    problems.append(f"{label}: theory marks cannot be more than the total marks.")
                    continue

                if has_lab:
                    lab_obtained = to_number(row.get("Lab Obtained"))
                    lab_total = to_number(row.get("Lab Total"), 100.0)
                    if credit < 2:
                        problems.append(f"{label}: a subject with lab needs at least 2 total credit hours (theory + 1 lab).")
                        continue
                    if lab_obtained is None:
                        problems.append(f"{label}: enter the lab marks.")
                        continue
                    if lab_total <= 0 or lab_obtained > lab_total:
                        problems.append(f"{label}: lab marks cannot be more than the lab total.")
                        continue
                    theory_credit, lab_credit = credit - 1.0, 1.0      # lab is always 1 credit
                else:
                    theory_credit, lab_credit = credit, 0.0
                    if any(hint in name.lower() for hint in LAB_SUBJECT_HINTS):
                        reminders.append(f"{label} usually has a lab. If yours does, tick \"Has Lab\" and enter the lab marks.")

                theory_percent = theory_obtained / theory_total * 100
                theory_gp, theory_letter = marks_to_grade(theory_percent)
                points = theory_gp * theory_credit
                percent_credit_sum = theory_percent * theory_credit
                if theory_letter == "F":
                    failed.append(f"{label} (theory)")
                theory_text = f"{theory_percent:.1f}% → {theory_letter} ({theory_gp:.2f})"
                theory_html = grade_chip(theory_percent, theory_letter, theory_gp)

                lab_text = "—"
                lab_html = "—"
                if has_lab:
                    lab_percent = lab_obtained / lab_total * 100
                    lab_gp, lab_letter = marks_to_grade(lab_percent)
                    points += lab_gp * lab_credit
                    percent_credit_sum += lab_percent * lab_credit
                    if lab_letter == "F":
                        failed.append(f"{label} (lab)")
                    lab_text = f"{lab_percent:.1f}% → {lab_letter} ({lab_gp:.2f})"
                    lab_html = grade_chip(lab_percent, lab_letter, lab_gp)

                total_points += points
                total_credits += credit
                weighted_percent += percent_credit_sum
                credit_text = f"{credit:g} ({theory_credit:g} + 1)" if has_lab else f"{credit:g}"
                result_rows.append({
                    "Subject": label,
                    "Credits": credit_text,
                    "Theory": theory_text,
                    "Lab": lab_text,
                    "Subject GPA": round(points / credit, 2),
                })
                table_rows.append({"name": label, "credit": credit_text, "theory": theory_html,
                                   "lab": lab_html, "gpa": gpa_pill(points / credit)})

            for message_text in problems:
                st.error(message_text)
            if not problems and not result_rows:
                st.warning("Add at least one subject with its marks.")
            elif not problems:
                semester_gpa = total_points / total_credits
                overall_percent = weighted_percent / total_credits
                result_df = pd.DataFrame(result_rows)

                metric_cols = st.columns(4 if prev_credits > 0 else 3)
                metric_cols[0].metric("Semester GPA", f"{semester_gpa:.2f} / 4.00")
                metric_cols[1].metric("Total Credits", f"{total_credits:g}")
                metric_cols[2].metric("Overall Percentage", f"{overall_percent:.1f}%")
                if prev_credits > 0:
                    new_cgpa = (prev_cgpa * prev_credits + total_points) / (prev_credits + total_credits)
                    metric_cols[3].metric("New CGPA", f"{new_cgpa:.2f}")

                st.html(result_table_html(table_rows))   # [NEW] styled table
                if failed:
                    st.warning("Grade F in: " + ", ".join(failed))
                for reminder in reminders:
                    st.info(reminder)
                st.caption("Calculated with the university grading policy (students admitted Fall 2016 onward): GPA = sum(grade point x credit hours) / total credit hours.")

                explanation = ask_ai(
                    "Explain this university student's semester result constructively and suggest a realistic "
                    "improvement plan. Grades use a 4.00 scale. Do not make harsh judgments. "
                    f"Subjects: {result_rows}. Semester GPA: {semester_gpa:.2f}. Overall percentage: {overall_percent:.1f}%."
                )
                st.markdown("### Study Guidance")
                st.markdown(explanation)

    # NOTES SUMMARIZER
    elif active == "notes":
        st.write("Paste your notes or attach a file (PDF, Word, PowerPoint, text) to get a clear summary.")
        with st.form("notes_form"):
            notes_text = st.text_area("Paste notes / lecture material", height=240)
            notes_upload = st.file_uploader(
                "Attach PDF, Word, PowerPoint, text or image file",
                type=["pdf", "docx", "pptx", "txt", "png", "jpg", "jpeg"],
                key="notes_upload"
            )
            summary_style = st.selectbox("Summary style", ["Easy language", "Detailed notes", "Bullet points", "Exam revision"])
            summarize = st.form_submit_button("Summarize Notes", use_container_width=True)
        # [NEW] read the attached file and use its text as the notes
        if summarize and notes_upload is not None and not notes_text.strip():
            notes_text, _notes_file_error = extract_file_text(notes_upload)
        if summarize:
            if not notes_text.strip():
                if notes_upload is not None:
                    st.warning("Could not read text from this file. Please paste the notes instead.")
                else:
                    st.warning("Please paste your notes or attach a file.")
            else:
                prompt = f"""
Summarize the following university study notes in {summary_style} style.
Keep important definitions, concepts and examples. Do not add unsupported facts.
Use clear headings and preserve technical terms.
NOTES:
{notes_text}
"""
                with st.spinner("Summarizing notes..."):
                    st.session_state.notes_summary = ask_ai(prompt)
        if st.session_state.notes_summary:
            st.markdown("### Summary")
            st.markdown(st.session_state.notes_summary)

    # RESEARCH PAPER FINDER
    elif active == "research":
        st.write("Search for up to five freely accessible academic papers.")
        with st.form("research_search_form"):
            topic = st.text_input(
                "Which research paper or topic would you like to search for?",
                value=st.session_state.research_topic,
                placeholder="e.g. Artificial Intelligence in Education"
            )
            search_clicked = st.form_submit_button("Search Research Papers", use_container_width=True)
        if search_clicked:
            if not topic.strip():
                st.warning("Please enter a topic.")
            elif search_research_papers is None:
                st.error("research_service.py could not be loaded. Check its dependencies.")
            else:
                try:
                    with st.spinner("Searching academic databases..."):
                        papers = search_research_papers(topic.strip(), max_results=5)
                    st.session_state.research_topic = topic.strip()
                    st.session_state.research_papers = papers or []
                    st.session_state.research_summary = None
                    if not papers:
                        st.info("No suitable freely accessible papers were found. Try another topic.")
                except Exception as error:
                    st.error("Research search failed. Check your internet connection and research_service.py.")
                    st.caption(str(error))
        papers = st.session_state.research_papers
        if papers:
            st.success(f"Found {len(papers)} paper(s) for: {st.session_state.research_topic}")
            for index, paper in enumerate(papers, start=1):
                title = paper.get("title") or "Title unavailable"
                with st.expander(f"{index}. {title}"):
                    st.write("**Authors:**", paper.get("authors") or "Unavailable")
                    st.write("**Year:**", paper.get("year") or "Unavailable")
                    st.write("**Source:**", paper.get("source") or "Unavailable")
                    if paper.get("doi"):
                        st.write("**DOI:**", paper["doi"])
                    if paper.get("free_access_url"):
                        st.markdown(f"[Open free access paper]({paper['free_access_url']})")
                    if paper.get("abstract"):
                        st.caption("Abstract available for summarization.")
                    else:
                        st.caption("No abstract available.")
            best_paper = next((p for p in papers if p.get("abstract")), None)
            if best_paper:
                if st.button("Generate AI Summary of Best Paper", key="research_summary_button"):
                    prompt = f"""
Summarize this research paper using ONLY its abstract.
Title: {best_paper.get('title', 'Unavailable')}
Authors: {best_paper.get('authors', 'Unavailable')}
Year: {best_paper.get('year', 'Unavailable')}
Abstract: {best_paper.get('abstract', '')}
Explain topic, purpose, key points and conclusion only if stated.
Do not invent results or methods. State that this is an abstract-based summary.
"""
                    with st.spinner("Generating abstract-based summary..."):
                        st.session_state.research_summary = ask_ai(prompt)
                if st.session_state.research_summary:
                    st.markdown("### Abstract-based AI Summary")
                    st.markdown(st.session_state.research_summary)
                    st.caption("This summary is based on the available abstract, not necessarily the full paper.")
            else:
                st.info("Papers were found, but none had an available abstract to summarize.")

    # SCHOLARSHIP FINDER
    elif active == "scholarship":
        st.write("Get scholarship-search guidance based on your study profile. Always verify deadlines and eligibility on official portals.")
        with st.form("scholarship_form"):
            country = st.selectbox("Study location", ["Pakistan", "China", "Germany", "Other"])
            level = st.selectbox("Study level", ["Undergraduate / Bachelor's", "Master's", "PhD"])
            field = st.text_input("Field of study", value="Computer Science")
            current_semester = st.selectbox("Current study stage", [str(x) for x in range(1, 9)])
            funding = st.selectbox("Funding needed", ["Fully funded", "Tuition fee support", "Any scholarship"])
            scholarship_search = st.form_submit_button("Find Scholarship Guidance", use_container_width=True)
        if scholarship_search:
            prompt = f"""
You are a careful scholarship information assistant.
Student profile: country of study={country}; level={level}; field={field};
semester/stage={current_semester}; funding preference={funding}.
Give a practical shortlist of scholarship programmes or official scholarship
portals that may be relevant. Clearly distinguish confirmed general programme
knowledge from details that must be checked. Do NOT invent current open calls,
deadlines, stipend amounts, eligibility or application links. Prioritize official
government/university sources and tell the student what to verify.
"""
            with st.spinner("Preparing scholarship guidance..."):
                st.session_state.scholarship_result = ask_ai(prompt)
        if st.session_state.scholarship_result:
            st.markdown("### Scholarship Guidance")
            st.markdown(st.session_state.scholarship_result)
            st.caption("This is guidance, not live verification of currently open scholarship calls.")


# ============================================================
# 9B. [NEW] CHAT HISTORY PAGE  (opened from the sidebar "Chat History" button)
#     Data comes from load_chat_history() - the same MySQL table as before.
# ============================================================

if in_history:
    st.html("""
    <div class="section-head">
      <div class="section-eyebrow">Your Account</div>
      <div class="section-title">Chat History</div>
      <div class="section-desc">Your previous questions and answers.</div>
    </div>
    """)
    try:
        saved_messages = load_chat_history(st.session_state.user_id, limit=100)
    except Exception as error:
        saved_messages = []
        st.error("Could not load your chat history.")
        st.caption(str(error))

    # pair up (question, answer) and show the newest first
    pairs = [
        (saved_messages[i]["content"], saved_messages[i + 1]["content"])
        for i in range(0, len(saved_messages) - 1, 2)
    ]
    pairs.reverse()

    history_search = st.text_input(
        "Search", placeholder="🔍  Search your past questions...",
        key="history_search", label_visibility="collapsed"
    )
    if history_search.strip():
        needle = history_search.strip().lower()
        pairs = [p for p in pairs if needle in p[0].lower() or needle in p[1].lower()]

    if not pairs:
        st.html("""
        <div class="empty-chat">
          <div style="font-size:34px">🕘</div>
          <b>No chats yet</b>
          Your conversations will appear here.
        </div>
        """)
    for number, (past_question, past_answer) in enumerate(pairs):
        label = past_question.replace("\n", " ").strip()
        label = label[:90] + ("…" if len(label) > 90 else "")
        with st.expander(f"💬  {label}"):
            st.markdown(f"**You:** {past_question}")
            st.markdown(past_answer)

    if saved_messages:
        with st.expander("🗑  Clear my history"):
            st.caption("This permanently deletes all your saved chats.")
            confirm_clear = st.checkbox("Yes, delete my chat history", key="confirm_clear_history")
            if st.button("Delete history", key="clear_history_button", disabled=not confirm_clear):
                try:
                    clear_student_chat_history(st.session_state.user_id)
                    st.session_state.messages = []
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not clear history: {error}")


# ============================================================
# 10. (the chat now lives inside the "Ask Helpdesk AI" card on the Home page - see section 9)
# ============================================================


# ============================================================
# 11. ADMIN PORTAL
# ============================================================

if st.session_state.user_id and st.session_state.user_role == "admin":
    try:
        active_students_total = get_student_count()
    except Exception:
        active_students_total = "—"

    st.html(f"""
    <div class="admin-banner">
      <div class="section-eyebrow light">Control Center</div>
      <div class="admin-title">Admin Dashboard</div>
      <div class="admin-desc">Manage student accounts, FAQs and records.</div>
    </div>
    <div class="stat-grid">
      <div class="stat-card"><b>{active_students_total}</b><span>Active Students</span></div>
      <div class="stat-card"><b>{len(st.session_state.faqs)}</b><span>FAQ Entries</span></div>
      <div class="stat-card"><b>{len(st.session_state.admins)}</b><span>Admin Accounts</span></div>
    </div>
    """)

    tab_students, tab_faqs, tab_status = st.tabs(
        ["Manage Students", "Manage FAQs", "System Status"]
    )

    with tab_students:
        st.subheader("Import Students From Excel")
        st.caption("Required sheet: Students. New students receive default password 12345; existing passwords are preserved.")
        with st.form("excel_import_form", clear_on_submit=True):
            uploaded_excel = st.file_uploader("Choose Excel file", type=["xlsx"])
            import_button = st.form_submit_button("Import Students", use_container_width=True)
        if import_button:
            if uploaded_excel is None:
                st.error("Please select an Excel file.")
            else:
                try:
                    added, updated, total = import_students_from_excel(uploaded_excel)
                    st.success(f"Import complete: {added} added, {updated} updated, {total} rows processed.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Excel import failed: {error}")

        st.divider()
        st.subheader("Registered Students")
        try:
            records = get_student_records(active_only=False)
            columns = [
                "Student DB ID", "Roll Number", "Full Name", "Email",
                "Department", "Degree Program", "Semester", "Section",
                "Batch / Session", "Status"
            ]
            students_df = pd.DataFrame(records, columns=columns)
            st.metric("Active Students", get_student_count())
            st.dataframe(students_df, use_container_width=True, hide_index=True)
        except Exception as error:
            st.error(f"Could not load student list: {error}")

        st.divider()
        st.subheader("Add New Student")
        with st.form("add_student_form"):
            new_roll = st.text_input("Roll Number")
            new_name = st.text_input("Full Name")
            new_department = st.text_input("Department")
            new_degree = st.text_input("Degree Program")
            new_semester = st.number_input("Semester", min_value=1, max_value=20, value=1)
            new_email = st.text_input("University Email (optional)")
            new_section = st.text_input("Section (optional)")
            new_batch = st.text_input("Batch / Session (optional)")
            add_button = st.form_submit_button("Add Student")
        if add_button:
            if not all([new_roll.strip(), new_name.strip(), new_department.strip(), new_degree.strip()]):
                st.error("Complete Roll Number, Full Name, Department and Degree Program.")
            else:
                try:
                    add_single_student(
                        new_roll, new_name, new_department, new_degree,
                        new_semester, new_email, new_section, new_batch
                    )
                    st.success("Student added. Initial password: 12345")
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not add student: {error}")

        st.divider()
        st.subheader("Edit Student Details")
        try:
            active_records = [r for r in get_student_records(active_only=True)]
            if active_records:
                record_options = {
                    f"{r[1]} — {r[2]}": r for r in active_records
                }
                selected_label = st.selectbox("Select student to edit", list(record_options.keys()))
                selected = record_options[selected_label]
                with st.form("edit_student_form"):
                    edit_name = st.text_input("Full Name", value=selected[2])
                    edit_email = st.text_input("University Email", value=selected[3] or "")
                    edit_department = st.text_input("Department", value=selected[4])
                    edit_degree = st.text_input("Degree Program", value=selected[5])
                    edit_semester = st.number_input("Semester", min_value=0, max_value=255, value=int(selected[6]))
                    edit_section = st.text_input("Section", value=selected[7] or "")
                    edit_batch = st.text_input("Batch / Session", value=selected[8] or "")
                    edit_button = st.form_submit_button("Save Student Changes")
                if edit_button:
                    if not all([edit_name.strip(), edit_department.strip(), edit_degree.strip()]):
                        st.error("Name, Department and Degree Program are required.")
                    else:
                        update_student_record(
                            selected[0], edit_name, edit_email, edit_department,
                            edit_degree, edit_semester, edit_section, edit_batch
                        )
                        st.success("Student details updated.")
                        st.rerun()
            else:
                st.info("No active student records.")
        except Exception as error:
            st.error(f"Could not edit student: {error}")

        st.divider()
        st.subheader("Reset Student Password")
        try:
            active_rolls = [r[1] for r in get_student_records(active_only=True)]
            if active_rolls:
                reset_roll = st.selectbox("Select student roll number", active_rolls, key="reset_student_roll")
                reset_password_value = st.text_input("New temporary password", type="password", key="admin_reset_pw")
                confirm_reset = st.text_input("Confirm temporary password", type="password", key="admin_reset_pw_confirm")
                if st.button("Reset Student Password", key="reset_student_password_button"):
                    if len(reset_password_value) < 8:
                        st.error("Temporary password must contain at least 8 characters.")
                    elif reset_password_value != confirm_reset:
                        st.error("Passwords do not match.")
                    else:
                        reset_student_password(reset_roll, reset_password_value)
                        st.success(f"Password reset for {reset_roll}. Share the temporary password privately.")
                        st.rerun()
        except Exception as error:
            st.error(f"Password reset failed: {error}")

        st.divider()
        st.subheader("Remove Student Account")
        st.caption("Remove uses soft deactivation. The student record and chat history remain in the database.")
        try:
            active_records = get_student_records(active_only=True)
            if active_records:
                remove_options = {f"{r[1]} — {r[2]}": r for r in active_records}
                remove_label = st.selectbox("Select student to deactivate", list(remove_options.keys()), key="remove_student_select")
                confirm_remove = st.checkbox("I confirm that this student account should be deactivated.")
                if st.button("Deactivate Student Account", key="deactivate_student_button"):
                    if not confirm_remove:
                        st.warning("Please confirm before deactivating.")
                    else:
                        deactivate_student(remove_options[remove_label][0])
                        st.success("Student account deactivated. Its records have been preserved.")
                        st.rerun()
        except Exception as error:
            st.error(f"Could not deactivate student: {error}")

    with tab_faqs:
        st.subheader("Edit Existing FAQ")
        faqs = st.session_state.faqs
        if faqs:
            faq_options = [
                f"FAQ {i+1} — {', '.join(f['keywords'][:2])}"
                for i, f in enumerate(faqs)
            ]
            selected_faq_label = st.selectbox("Select FAQ", faq_options)
            selected_faq = faqs[faq_options.index(selected_faq_label)]
            edited_keywords = st.text_input(
                "Keywords (comma separated)",
                value=", ".join(selected_faq["keywords"]),
                key=f"edit_keywords_{selected_faq['faq_id']}"
            )
            edited_answer = st.text_area(
                "Answer", value=selected_faq["answer"],
                height=140, key=f"edit_answer_{selected_faq['faq_id']}"
            )
            if st.button("Update FAQ"):
                keywords = [x.strip().lower() for x in edited_keywords.split(",") if x.strip()]
                if keywords and edited_answer.strip():
                    try:
                        update_faq_in_db(selected_faq["faq_id"], keywords, edited_answer.strip())
                        st.session_state.faqs = load_faqs_from_db()
                        st.success("FAQ updated.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"FAQ update failed: {error}")
                else:
                    st.error("Keywords and answer cannot be empty.")
        else:
            st.info("No FAQs available.")
        st.divider()
        st.subheader("Add New FAQ")
        with st.form("new_faq_form"):
            new_keywords = st.text_input("New FAQ keywords (comma separated)")
            new_answer = st.text_area("New FAQ answer")
            add_faq_button = st.form_submit_button("Add FAQ")
        if add_faq_button:
            keywords = [x.strip().lower() for x in new_keywords.split(",") if x.strip()]
            if keywords and new_answer.strip():
                try:
                    add_faq_to_db(keywords, new_answer.strip())
                    st.session_state.faqs = load_faqs_from_db()
                    st.success("New FAQ added.")
                    st.rerun()
                except Exception as error:
                    st.error(f"FAQ could not be added: {error}")
            else:
                st.error("Please enter keywords and an answer.")

    with tab_status:
        st.subheader("Connected Services")
        st.write("MySQL database: Connected (the app reached the database during startup).")
        if get_ai_status is not None:
            try:
                st.write("AI provider status:")
                st.json(get_ai_status())
            except Exception:
                st.caption("AI provider status could not be read.")
        else:
            st.caption("AI status helper is not available in ai_service.py.")
        st.caption("Research service: " + ("Loaded" if search_research_papers else "Not loaded"))


# ============================================================
# 12. FOOTER
# ============================================================

st.html(f"""
<div class="site-footer">
  <div class="footer-logo" style="{logo_bg}"></div>
  <div>
    <div class="footer-main">Helpdesk AI</div>
    <div class="footer-sub">University of Rasul, Mandi Bahauddin</div>
  </div>
  <div class="footer-right">Learn • Grow • Excel</div>
</div>
""")
