# ai-sales-analytics-assistant
Building an AI-powered data assistant that lets users talk directly to sales databases and instantly see visual chart trends.
# AI-Powered Financial & Sales Analytics Assistant

An interactive conversational BI assistant that enables users to query structured SQL sales databases using plain English and automatically visualize insights.

## Key Features
- **Structured SQL RAG Pipeline:** Uses **LlamaIndex (`NLSQLTableQueryEngine`)** to index database schemas and ground LLM outputs in real tabular records.
- **Natural Language to SQL:** Leverages **Google Gemini** to translate analytical questions into executable SQLite queries.
- **Dynamic Visual Insights:** Built with **Streamlit** and **Plotly** to render responsive bar, pie, and time-series trend charts automatically from query results.

## Quickstart
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
