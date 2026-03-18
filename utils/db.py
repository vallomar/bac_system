import os
import json
import sqlite3
import pandas as pd
from utils.smart_columns import detect_columns

DB_DIR = "database"
DB_PATH = os.path.join(DB_DIR, "mauri_fast.db")
DATA_DIR = "data"

def ensure_dirs():
    os.makedirs(DB_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

def get_connection():
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_file TEXT,
        student_id TEXT,
        name_fr TEXT,
        name_ar TEXT,
        score_text TEXT,
        score_value REAL,
        decision TEXT,
        wilaya_fr TEXT,
        wilaya_ar TEXT,
        school TEXT,
        series TEXT,
        search_text TEXT,
        raw_json TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS imported_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_name TEXT UNIQUE,
        imported_at TEXT DEFAULT CURRENT_TIMESTAMP,
        total_rows INTEGER DEFAULT 0,
        detected_columns TEXT
    )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_records_source_file ON records(source_file)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_records_student_id ON records(student_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_records_score_value ON records(score_value)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_records_decision ON records(decision)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_records_wilaya_fr ON records(wilaya_fr)")

    conn.commit()
    conn.close()

def read_any_file(path):
    if path.lower().endswith(".csv"):
        return pd.read_csv(path)
    return pd.read_excel(path)

def safe_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()

def safe_score(value):
    try:
        if pd.isna(value):
            return None
        text = str(value).replace(",", ".").strip()
        return float(text)
    except Exception:
        return None

def list_local_files():
    ensure_dirs()
    return [f for f in os.listdir(DATA_DIR) if f.lower().endswith((".xlsx", ".xls", ".csv"))]

def list_imported_files():
    init_db()
    conn = get_connection()
    rows = conn.execute("""
        SELECT file_name, imported_at, total_rows, detected_columns
        FROM imported_files
        ORDER BY imported_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def import_file_to_db(file_path):
    init_db()
    file_name = os.path.basename(file_path)

    conn = get_connection()
    cur = conn.cursor()

    exists = cur.execute(
        "SELECT file_name FROM imported_files WHERE file_name = ?",
        (file_name,)
    ).fetchone()

    if exists:
        conn.close()
        return False, f"{file_name} is already imported."

    df = read_any_file(file_path)
    df.columns = [str(c).strip() for c in df.columns]

    detected = detect_columns(df.columns)

    rows_to_insert = []

    for _, row in df.iterrows():
        raw = {col: safe_text(row[col]) for col in df.columns}

        student_id = safe_text(row[detected["student_id"]]) if "student_id" in detected else ""
        name_fr = safe_text(row[detected["name_fr"]]) if "name_fr" in detected else ""
        name_ar = safe_text(row[detected["name_ar"]]) if "name_ar" in detected else ""
        decision = safe_text(row[detected["decision"]]) if "decision" in detected else ""
        wilaya_fr = safe_text(row[detected["wilaya_fr"]]) if "wilaya_fr" in detected else ""
        wilaya_ar = safe_text(row[detected["wilaya_ar"]]) if "wilaya_ar" in detected else ""
        school = safe_text(row[detected["school"]]) if "school" in detected else ""
        series = safe_text(row[detected["series"]]) if "series" in detected else ""

        score_text = safe_text(row[detected["score"]]) if "score" in detected else ""
        score_value = safe_score(row[detected["score"]]) if "score" in detected else None

        if student_id.isdigit():
            student_id = student_id.zfill(5)

        search_text = " ".join([
            student_id, name_fr, name_ar, decision, wilaya_fr, wilaya_ar, school, series
        ]).lower()

        rows_to_insert.append((
            file_name,
            student_id,
            name_fr,
            name_ar,
            score_text,
            score_value,
            decision,
            wilaya_fr,
            wilaya_ar,
            school,
            series,
            search_text,
            json.dumps(raw, ensure_ascii=False)
        ))

    cur.executemany("""
        INSERT INTO records (
            source_file, student_id, name_fr, name_ar, score_text, score_value,
            decision, wilaya_fr, wilaya_ar, school, series, search_text, raw_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows_to_insert)

    cur.execute("""
        INSERT INTO imported_files (file_name, total_rows, detected_columns)
        VALUES (?, ?, ?)
    """, (file_name, len(rows_to_insert), json.dumps(detected, ensure_ascii=False)))

    conn.commit()
    conn.close()

    return True, f"Imported {file_name} successfully with {len(rows_to_insert)} rows."

def search_records(source_file=None, query="", decisions=None, wilayas=None, series_list=None,
                   min_score=None, max_score=None, limit=100):
    init_db()
    conn = get_connection()

    sql = "SELECT * FROM records WHERE 1=1"
    params = []

    if source_file:
        sql += " AND source_file = ?"
        params.append(source_file)

    if query.strip():
        sql += " AND search_text LIKE ?"
        params.append(f"%{query.strip().lower()}%")

    if decisions:
        sql += f" AND decision IN ({','.join(['?'] * len(decisions))})"
        params.extend(decisions)

    if wilayas:
        sql += f" AND wilaya_fr IN ({','.join(['?'] * len(wilayas))})"
        params.extend(wilayas)

    if series_list:
        sql += f" AND series IN ({','.join(['?'] * len(series_list))})"
        params.extend(series_list)

    if min_score is not None:
        sql += " AND score_value >= ?"
        params.append(min_score)

    if max_score is not None:
        sql += " AND score_value <= ?"
        params.append(max_score)

    sql += " ORDER BY score_value DESC NULLS LAST, id DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(sql, params).fetchall()
    conn.close()

    data = [dict(r) for r in rows]
    return pd.DataFrame(data)

def get_unique_values(column_name, source_file=None):
    init_db()
    conn = get_connection()

    sql = f'SELECT DISTINCT {column_name} AS val FROM records WHERE {column_name} IS NOT NULL AND {column_name} != ""'
    params = []

    if source_file:
        sql += " AND source_file = ?"
        params.append(source_file)

    sql += " ORDER BY val"
    rows = conn.execute(sql, params).fetchall()
    conn.close()

    return [r["val"] for r in rows]

def get_score_range(source_file=None):
    init_db()
    conn = get_connection()

    sql = "SELECT MIN(score_value) AS mn, MAX(score_value) AS mx FROM records WHERE score_value IS NOT NULL"
    params = []

    if source_file:
        sql += " AND source_file = ?"
        params.append(source_file)

    row = conn.execute(sql, params).fetchone()
    conn.close()

    mn = row["mn"] if row and row["mn"] is not None else 0.0
    mx = row["mx"] if row and row["mx"] is not None else 20.0
    return float(mn), float(mx)

def get_stats(source_file=None):
    init_db()
    conn = get_connection()
    params = []

    file_filter = ""
    if source_file:
        file_filter = " WHERE source_file = ?"
        params.append(source_file)

    total = conn.execute(
        f"SELECT COUNT(*) AS c FROM records{file_filter}",
        params
    ).fetchone()["c"]

    decision_df = pd.read_sql_query(
        f"SELECT decision, COUNT(*) AS total FROM records{file_filter} GROUP BY decision ORDER BY total DESC",
        conn,
        params=params
    )

    wilaya_df = pd.read_sql_query(
        f"SELECT wilaya_fr, COUNT(*) AS total FROM records{file_filter} GROUP BY wilaya_fr ORDER BY total DESC LIMIT 10",
        conn,
        params=params
    )

    top_df = pd.read_sql_query(
        f"SELECT name_fr, name_ar, student_id, school, wilaya_fr, score_text, score_value FROM records{file_filter} ORDER BY score_value DESC LIMIT 15",
        conn,
        params=params
    )

    conn.close()
    return total, decision_df, wilaya_df, top_df