import sqlite3
import time

BLOCKED = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "REPLACE", "TRUNCATE"]

def validate_sql(sql):
    clean = sql.strip().rstrip(";")
    upper = clean.upper()
    if not upper.startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed")
    for word in BLOCKED:
        if word in upper:
            raise ValueError(f"Blocked keyword: {word}")
    if ";" in clean:
        raise ValueError("Multiple statements are not allowed")
    return clean

def execute_safe_query(sql, db_path="shop.db", row_limit=100, timeout_seconds=5):
    clean_sql = validate_sql(sql)
    conn = sqlite3.connect(db_path)
    start = time.time()

    def check_timeout():
        if time.time() - start > timeout_seconds:
            return 1
        return 0

    conn.set_progress_handler(check_timeout, 1000)
    try:
        cursor = conn.cursor()
        cursor.execute(clean_sql)
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchmany(row_limit + 1)
        truncated = len(rows) > row_limit
        if truncated:
            rows = rows[:row_limit]
            print(f"Note: Result truncated to {row_limit} rows.")
        return columns, rows
    finally:
        conn.close()

KEYWORDS = {
    "customers": ["customer", "city", "region", "name", "who"],
    "products": ["product", "category", "price", "item"],
    "orders": ["order", "date", "status", "completed", "pending"],
    "order_items": ["sales", "revenue", "quantity", "total", "sold","spent","spend","money","amount","bought"],
}

RELATED = {
    "order_items": ["orders", "products","customers"],
    "orders": ["customers"],
}

class ReadOnlyDB:
    def __init__(self, db_path="store.db"):
        self.db_path = db_path

    def get_schema(self, question=None):
        conn = sqlite3.connect(self.db_path)
        try:
            rows = conn.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='table'"
            ).fetchall()
        finally:
            conn.close()

        tables = {name: sql for name, sql in rows if sql}
        if not question:
            return "\n\n".join(tables.values())

        q = question.lower()
        selected = []
        for table, words in KEYWORDS.items():
            if table in tables and any(w in q for w in words):
                selected.append(table)

        if not selected:
            selected = list(tables.keys())

        for table in list(selected):
            for related in RELATED.get(table, []):
                if related in tables and related not in selected:
                    selected.append(related)

        print("Selected tables:", selected)
        return "\n\n".join(tables[t] for t in selected)

    def execute_safe(self, sql):
        return execute_safe_query(sql, db_path=self.db_path)
