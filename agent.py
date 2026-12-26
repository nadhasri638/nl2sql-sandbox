import os
import json
import requests
from dotenv import load_dotenv
from db_guard import ReadOnlyDB

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

def generate_sql(question, schema, error_history=None):
    system_prompt = f"""
You are an expert SQLite data analyst. Convert the user's question into a valid, read-only SQLite query.

Rules:
1. ONLY generate SELECT queries. Never modify data.
2. Use ONLY the tables and columns defined in the schema below.
3. Use explicit JOIN conditions based on foreign keys.
4. Return ONLY JSON in this format: {{"reasoning": "your reasoning", "sql_query": "your SQL"}}
5. No markdown, no explanation outside JSON.
6. Status values are exactly 'Completed' and 'Pending' with capital first letter. For text comparison, use COLLATE NOCASE.

Database Schema:
{schema}
"""
    messages = [{"role": "system", "content": system_prompt}]
    messages.append({"role": "user", "content": f"Question: {question}"})

    if error_history:
        for attempt in error_history:
            messages.append({"role": "assistant", "content": attempt["sql"]})
            messages.append({
                "role": "user",
                "content": f"That query failed with database error: {attempt['error']}. Fix the SQL query and return JSON again."
            })

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openai/gpt-oss-120b",
            "messages": messages,
            "response_format": {"type": "json_object"},
            "temperature": 0.0
        },
        timeout=60
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return json.loads(content)

def ask_database(question, db_path="store.db", max_retries=3):
    db = ReadOnlyDB(db_path)
    schema = db.get_schema(question)
    error_history = []

    for attempt in range(1, max_retries + 1):
        print(f"\n--- Attempt {attempt} ---")
        llm_output = generate_sql(question, schema, error_history)
        sql = llm_output["sql_query"]
        print(f"Reasoning: {llm_output.get('reasoning')}")
        print(f"Generated SQL: {sql}")
        if not sql:
            print("Blocked: AI refused to generate SQL.")
            return {"columns": [], "rows": [], "sql": None}   

        try:
            columns, rows = db.execute_safe(sql)
            print("Success!")
            return {"columns": columns, "rows": rows, "sql": sql}
        except Exception as e:
            error_msg = str(e)
            print(f"Execution Failed: {error_msg}")
            error_history.append({"sql": sql, "error": error_msg})

    raise RuntimeError(f"Failed after {max_retries} attempts.")
def summarize_result(question, columns, rows):
    if not rows:
        return "No data found for this question."

    prompt = f"""
Question: {question}
Columns: {columns}
Rows: {rows}

Explain this result in 2-3 simple sentences.
Use the actual names and numbers from the rows.
Do not mention SQL.
"""
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openai/gpt-oss-120b",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    question = input("Question: ")
    result = ask_database(question)
    print("\nFinal Result:", result)
    summary = summarize_result(question, result["columns"], result["rows"])
    print("\nSummary:", summary)
