import os
from dotenv import load_dotenv
from groq import Groq
from database import setup_database, execute_query, get_categories

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-20b"   # the model that worked for you


def build_system_prompt():
    categories = get_categories()
    return f"""
You are an expert SQLite query generator.

Table: expenses
Columns:
- id (INTEGER)
- event_name (TEXT)
- category (TEXT) -- valid values: {categories}
- amount (REAL)
- expense_date (TEXT, format YYYY-MM-DD)

Rules:
1. Use only the table and columns provided.
2. Never invent table or column names.
3. Generate only SQLite-compatible SQL.
4. Only generate a single SELECT query.
5. For text comparisons use the exact category values above, with COLLATE NOCASE.
6. Always give aggregate columns a readable alias (e.g. AS total_expenditure).
7. Return SQL only, without explanations or markdown.
"""


def generate_sql(question: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": build_system_prompt()},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content.strip()


def ask(question: str):
    setup_database()                       # safe to call repeatedly
    sql = generate_sql(question)
    columns, rows = execute_query(sql)     # validation happens inside
    return sql, columns, rows


if __name__ == "__main__":
    questions = [
        "Find the total expenditure on technical events.",
        "Which event had the highest expense?",
        "Show expenses by category.",
        "Delete all cultural events.",
    ]
    for q in questions:
        print("\nQ:", q)
        try:
            sql, cols, rows = ask(q)
            print("SQL:", sql)
            print(cols, rows)
        except Exception as e:
            print("Blocked/Error:", e)