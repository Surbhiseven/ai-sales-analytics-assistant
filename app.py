import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine
from llama_index.core import SQLDatabase, Settings
from llama_index.core.query_engine import NLSQLTableQueryEngine
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from seed_db import create_sample_db

st.set_page_config(page_title="AI Financial & Sales Analytics", layout="wide")

DB_PATH = "sales_data.db"
if not os.path.exists(DB_PATH):
    create_sample_db(DB_PATH)

st.title("📊 AI-Powered Financial & Sales Analytics Assistant")
st.caption("Natural Language to SQL RAG Workflow powered by LlamaIndex, Gemini & Plotly")

# Sidebar configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Gemini API Key", type="password", value=os.getenv("GEMINI_API_KEY", ""))
    st.markdown("---")
    st.subheader("Database Schema (`sales_records`)")
    st.code("""
- order_id (TEXT)
- order_date (TEXT, YYYY-MM-DD)
- region (TEXT)
- segment (TEXT)
- category (TEXT)
- sub_category (TEXT)
- quantity (INT)
- sales (FLOAT)
- discount (FLOAT)
- profit (FLOAT)
    """, language="sql")

# Quick preview of raw data
with st.expander("Preview Raw Sales Database"):
    conn = sqlite3.connect(DB_PATH)
    preview_df = pd.read_sql_query("SELECT * FROM sales_records LIMIT 10", conn)
    conn.close()
    st.dataframe(preview_df, use_container_width=True)

@st.cache_resource
def init_query_engine(gemini_key: str):
    llm = GoogleGenAI(model="gemini-3.5-flash-lite", api_key=gemini_key)
    embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-2", api_key=gemini_key)
    
    Settings.llm = llm
    Settings.embed_model = embed_model
    
    engine = create_engine(f"sqlite:///{DB_PATH}")
    sql_database = SQLDatabase(engine, include_tables=["sales_records"])
    return NLSQLTableQueryEngine(
        sql_database=sql_database,
        tables=["sales_records"],
        llm=llm,
        embed_model=embed_model
    )

def auto_render_chart(df: pd.DataFrame):
    """Automatically selects and renders an appropriate Plotly chart based on returned columns."""
    if df.empty or len(df.columns) < 2:
        return

    num_cols = df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=["number"]).columns.tolist()

    if not num_cols:
        return

    y_col = num_cols[0]
    x_col = cat_cols[0] if cat_cols else df.columns[0]

    # Time series detection
    if any(k in x_col.lower() for k in ["date", "month", "year", "time"]):
        fig = px.line(df, x=x_col, y=y_col, markers=True, title=f"{y_col} Trend over {x_col}")
    elif len(df) <= 12 and cat_cols:
        col1, col2 = st.columns(2)
        with col1:
            fig_bar = px.bar(df, x=x_col, y=y_col, color=x_col, title=f"{y_col} by {x_col}")
            st.plotly_chart(fig_bar, use_container_width=True)
        with col2:
            fig_pie = px.pie(df, names=x_col, values=y_col, title=f"{y_col} Share by {x_col}")
            st.plotly_chart(fig_pie, use_container_width=True)
        return
    else:
        fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")

    st.plotly_chart(fig, use_container_width=True)

# Sample prompts
st.markdown("### Ask a question about your sales data")
sample_queries = [
    "Show total sales and profit by category",
    "What is the monthly sales trend across 2024 and 2025?",
    "Compare total revenue across regions",
    "Top 5 sub-categories by total profit"
]
selected_sample = st.selectbox("Or choose a sample query:", [""] + sample_queries)
user_query = st.text_input("Enter your natural language query:", value=selected_sample)

if st.button("Analyze", type="primary"):
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
    elif not user_query.strip():
        st.warning("Please enter a query.")
    else:
        with st.spinner("Generating SQL & retrieving insights..."):
            try:
                query_engine = init_query_engine(api_key)
                response = query_engine.query(user_query)
                
                generated_sql = response.metadata.get("sql_query", "")
                
                st.subheader("AI Executive Summary")
                st.write(str(response))
                
                if generated_sql:
                    with st.expander("View Generated SQL Script"):
                        st.code(generated_sql, language="sql")
                    
                    # Execute SQL directly to get a clean DataFrame for Plotly
                    conn = sqlite3.connect(DB_PATH)
                    result_df = pd.read_sql_query(generated_sql, conn)
                    conn.close()
                    
                    st.subheader("Visual Analytics & Retrieved Data")
                    auto_render_chart(result_df)
                    st.dataframe(result_df, use_container_width=True)
                    
            except Exception as e:
                st.error(f"Error executing RAG pipeline: {e}")