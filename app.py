import pandas as pd
import plotly.express as px
import streamlit as st

from llm import ask

st.set_page_config(page_title="BI Query Agent", page_icon="📊", layout="wide")

st.title("📊 Business Intelligence Query Agent")
st.caption("Ask questions about STC IITR event expenses in plain English. "
           "Data shown is simulated for demonstration.")

# Sidebar
with st.sidebar:
    st.header("Try an example")
    examples = [
        "Find the total expenditure on technical events.",
        "Which event had the highest expense?",
        "Show expenses by category.",
        "Show total expense for each event.",
        "What was spent in March 2026?",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["question"] = ex

    st.divider()
    st.markdown("**How it works**\n\n"
                "1. LLM converts your question to SQL\n"
                "2. SQL is validated (SELECT only)\n"
                "3. Runs on a read-only SQLite connection\n"
                "4. Results shown as table and chart")

# Main input
question = st.text_input(
    "Your question",
    value=st.session_state.get("question", ""),
    placeholder="e.g. Show expenses by category",
)

if st.button("Run query", type="primary") and question.strip():
    with st.spinner("Generating SQL and fetching results..."):
        try:
            sql, columns, rows = ask(question)
        except Exception as e:
            st.error(f"Could not run this query: {e}")
            st.stop()

    st.subheader("Generated SQL")
    st.code(sql, language="sql")

    if not rows or all(v is None for row in rows for v in row):
        st.warning("No matching data found.")
        st.stop()

    df = pd.DataFrame(rows, columns=columns)

    # Single value -> metric card
    if df.shape == (1, 1):
        value = df.iloc[0, 0]
        label = columns[0].replace("_", " ").title()
        if isinstance(value, (int, float)):
            st.metric(label, f"₹{value:,.0f}")
        else:
            st.metric(label, str(value))
    else:
        left, right = st.columns([1, 1])
        with left:
            st.subheader("Table")
            st.dataframe(df, use_container_width=True)
        with right:
            numeric_cols = df.select_dtypes("number").columns
            if len(df) > 1 and len(numeric_cols) >= 1 and df.shape[1] >= 2:
                st.subheader("Chart")
                x_col = df.columns[0]
                y_col = numeric_cols[-1]
                fig = px.bar(df, x=x_col, y=y_col, text_auto=True)
                st.plotly_chart(fig, use_container_width=True)