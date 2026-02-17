import sqlite3

conn = sqlite3.connect("vacancies.db", check_same_thread=False)
cursor = conn.cursor()

# Создаем таблицу
cursor.execute("""
CREATE TABLE IF NOT EXISTS vacancies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT,
    user_id INTEGER,
    status TEXT
)
""")
conn.commit()

# Исправлено: добавили аргумент status
def add_vacancy(text, user_id, status="pending"):
    cursor.execute(
        "INSERT INTO vacancies (text, user_id, status) VALUES (?, ?, ?)",
        (text, user_id, status)
    )
    conn.commit()
    return cursor.lastrowid

def get_pending():
    cursor.execute("SELECT id, text, user_id FROM vacancies WHERE status='pending'")
    return cursor.fetchall()

def approve(vacancy_id):
    # Сначала берем данные
    cursor.execute("SELECT text, user_id FROM vacancies WHERE id=?", (vacancy_id,))
    res = cursor.fetchone()
    if res:
        # Меняем статус на одобрено
        cursor.execute("UPDATE vacancies SET status='approved' WHERE id=?", (vacancy_id,))
        conn.commit()
        return res # возвращает (text, user_id)
    return None