\# NL2SQL Sandbox



Ask questions in plain English and get answers from a SQL database.

The app uses an LLM to convert natural language into SQL, validates

the query for safety, runs it on SQLite, and shows the result in a

Flask web UI.



\## Example

Question: "Which product sold the most?"

Generated SQL: SELECT name FROM products ORDER BY sold DESC LIMIT 1;



\## How it works

1\. User types a question in the Flask UI (app.py)

2\. agent.py sends the question and database schema to Groq LLM

3\. db\_guard.py checks the generated SQL: only SELECT is allowed,

&#x20;  no DROP, DELETE, or UPDATE

4\. The safe query runs on store.db (SQLite) and results are shown



\## Tech stack

\- Python, Flask

\- Groq API (LLM)

\- SQLite



\## Run locally

pip install -r requirements.txt



Create a .env file:

GROQ\_API\_KEY=your\_key\_here



python setup\_db.py

python app.py



Then open http://127.0.0.1:5000



\## Safety

\- Read-only queries only, enforced in db\_guard.py

\- API key stored in .env, never committed to Git

