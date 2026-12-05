# Business Intelligence Query Agent

Ask a question about event expenses in plain English and get the answer back as a number, a table and a chart. No SQL needed.

![Dashboard screenshot]mages/dashboard-query.png
![Asking a question and seeing the generated SQL](/home/hemant/Bi-Query-Agent/images/Bi-SQl Query.png)
![Results table and chart](/home/hemant/Bi-Query-Agent/images/table&chart.png)
> This project is based on the kind of expense tracking STC IIT Roorkee does for its events. All the data in it is **simulated**. I made it up for the demo.

## Why I built this

Most people who need numbers from a database don't know SQL. If someone on a student body wants to know "how much did we spend on technical events?", they usually have to ask the one person who can write the query.

I wanted to see if an LLM could be that person, but safely. Getting an LLM to write SQL is the easy part. Making sure it can't wreck the database when it gets something wrong was the part I cared about most.

## How it works

1. You type a question, like *"Which event had the highest expense?"*
2. The LLM (Groq, `gpt-oss-20b`) turns it into a SQLite query, using the table schema I give it.
3. My code checks the query before running it. Only a single `SELECT` is allowed.
4. The query runs on a read-only database connection.
5. Streamlit shows the SQL that was generated, plus the result as a metric card, or a table and bar chart (Plotly) when there are multiple rows.

I show the generated SQL on screen on purpose. If the LLM misreads a question, you can see exactly what it did instead of trusting a number blindly.

## Keeping it safe

I don't trust the LLM to behave, so the safety doesn't depend on it:

- **Validation:** anything that isn't a single `SELECT` is rejected, and so are queries containing words like `DROP`, `DELETE`, `UPDATE` or `INSERT`.
- **Read-only connection:** the database is opened in read-only mode, so even if the validation missed something, nothing could be written or deleted.

Asking it to "delete all cultural events" gets blocked with an error, which is what I wanted.

## A bug that taught me something

My first working version returned `None` for "total expenditure on technical events". The SQL looked fine, so it took me a moment to spot the problem: the model wrote `category = 'technical'`, but my data stores it as `'Technical'`, and SQLite's `=` is case-sensitive.

I fixed it in two ways. The app now reads the real category values from the database and puts them in the prompt, so the model doesn't have to guess. I also told it to compare text with `COLLATE NOCASE`. Giving the model real schema and real values made a bigger difference than any wording tweak in the prompt.

I also found that my first `database.py` inserted the sample data every time the file was imported, so totals would have grown with each run. I moved the setup into a function that only inserts when the table is empty.

## Tech stack

Python, SQLite, Groq API, Streamlit, Plotly, Pandas

## Run it yourself

```bash
git clone https://github.com/<your-username>/bi-query-agent.git
cd bi-query-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then add your own GROQ_API_KEY
streamlit run app.py
```

## Questions to try

- Find the total expenditure on technical events
- Which event had the highest expense?
- Show expenses by category
- Show total expense for each event

## What it can't do (yet)

- It only knows one table, so no joins across tables.
- It can still misread vague questions. That's why the SQL is displayed.
- The data is simulated and small, so I haven't tested it on a large real database.

## What I'd add next

- Support for multiple tables
- If a query fails, send the error back to the LLM and let it retry once
- A small test set of questions with known correct answers
- Saved query history

## About me

I'm Hemant, a mechanical engineering student at IIT Roorkee interested in data and AI. This is the second project in my portfolio.