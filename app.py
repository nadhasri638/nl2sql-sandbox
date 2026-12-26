from flask import Flask, request, render_template_string
from agent import ask_database, summarize_result

app = Flask(__name__)

PAGE = """
<!doctype html>
<html>
<head>
<title>Ask My Database</title>
<style>
body { font-family: Arial; max-width: 800px; margin: 40px auto; padding: 20px; background: #f4f6f8; }
h1 { text-align: center; }
form { display: flex; gap: 10px; }
input { flex: 1; padding: 12px; font-size: 16px; border: 1px solid #ccc; border-radius: 8px; }
button { padding: 12px 20px; font-size: 16px; background: #2563eb; color: white; border: none; border-radius: 8px; cursor: pointer; }
.box { background: white; padding: 20px; margin-top: 20px; border-radius: 10px; }
table { border-collapse: collapse; width: 100%; margin-top: 10px; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background: #2563eb; color: white; }
code { background: #eef2ff; padding: 10px; display: block; border-radius: 8px; overflow-x: auto; }
.error { color: red; }
</style>
</head>
<body>
<h1>Ask My Database</h1>
<form method="post">
<input name="question" placeholder="Example: Show total sales by region" value="{{ question }}" required>
<button type="submit">Ask</button>
</form>

{% if error %}
<div class="box error">{{ error }}</div>
{% endif %}

{% if result %}
<div class="box">
<h3>Summary</h3>
<p>{{ summary }}</p>
<h3>Result</h3>
<table>
<tr>{% for c in result.columns %}<th>{{ c }}</th>{% endfor %}</tr>
{% for row in result.rows %}
<tr>{% for cell in row %}<td>{{ cell }}</td>{% endfor %}</tr>
{% endfor %}
</table>
<h3>Generated SQL</h3>
<code>{{ result.sql }}</code>
</div>
{% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    result = None
    summary = ""
    error = ""
    if request.method == "POST":
        question = request.form["question"]
        try:
            result = ask_database(question)
            summary = summarize_result(question, result["columns"], result["rows"])
        except Exception as e:
            error = str(e)
    return render_template_string(PAGE, question=question, result=result, summary=summary, error=error)

if __name__ == "__main__":
    app.run(debug=True)