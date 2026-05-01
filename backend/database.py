import os, sqlite3, pandas as pd

DB_PATH  = os.path.join("data", "insights.db")
DATA_DIR = "data"
TABLES   = ["movies","viewers","watch_activity","reviews","marketing_spend","regional_performance"]

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = get_connection()
    for table in TABLES:
        path = os.path.join(DATA_DIR, f"{table}.csv")
        if not os.path.exists(path):
            print(f"⚠️  {table}.csv not found")
            continue
        df = pd.read_csv(path)
        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"✅ Loaded {table} ({len(df)} rows)")
    conn.commit()
    conn.close()

def run_query(sql: str):
    if not sql.strip().upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries allowed.")
    conn = get_connection()
    try:
        cursor = conn.execute(sql)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def get_schema():
    conn = get_connection()
    parts = []
    for t in TABLES:
        try:
            cols = conn.execute(f"PRAGMA table_info({t})").fetchall()
            parts.append(f"{t}(" + ", ".join(c["name"] for c in cols) + ")")
        except: pass
    conn.close()
    return "\n".join(parts)
