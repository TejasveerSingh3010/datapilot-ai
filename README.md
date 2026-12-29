# DataPilot AI

An AI-powered analytics copilot that allows users to query SQL databases using natural language.

DataPilot AI dynamically ingests SQLite databases, generates optimized SQL queries using Large Language Models (LLMs), executes them safely, and produces interactive visualizations along with AI-generated business insights.

---

## Features

### Natural Language to SQL

Ask questions in plain English and automatically generate SQL queries.

**Examples:**

* Top 10 customers by total spending
* Revenue by country
* Monthly sales trend
* Most popular products

### Dynamic Database Upload

Upload any SQLite database and instantly start querying it without modifying the code.

Supported formats:

* `.db`
* `.sqlite`
* `.sqlite3`

### AI-Powered Business Insights

Beyond generating SQL, DataPilot AI analyzes query results and produces concise business insights.

Example:

> Revenue is highly concentrated among a small subset of customers, indicating strong customer concentration risk.

### Interactive Visualizations

Automatically generates charts based on query results.

Supported visualizations:

* Bar Charts
* Line Charts
* Pie Charts

### Self-Correcting SQL Engine

If the generated SQL fails, the system automatically attempts to fix and rerun the query before returning an error.

### Modern Analytics Interface

Features a clean SaaS-style UI with:

* Analytics dashboard layout
* KPI cards
* Query history
* SQL inspection
* CSV export

---

## Tech Stack

### Frontend

* Streamlit

### AI / LLM

* LangChain
* Groq API
* GPT-OSS 120B (set `GROQ_MODEL` to use another)

### Data Processing

* Pandas
* SQLite

### Visualization

* Plotly

### Environment Management

* Python Dotenv

---

## Architecture

```text
User Question
      │
      ▼
LLM SQL Generator
      │
      ▼
Generated SQL
      │
      ▼
SQLite Database
      │
      ▼
Query Results
      │
      ├────────► Visualization Engine
      │
      └────────► AI Business Insight Engine
```

---

## Project Structure

```text
datapilot-ai/
│
├── app.py
├── sql_generator.py
├── schema.py
├── setup_db.py
├── requirements.txt
├── .env
│
├── data/
│   └── ecommerce.db
│
└── uploads/
```

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/TejasveerSingh3010/datapilot-ai.git
cd datapilot-ai
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

**Windows**

```bash
venv\Scripts\activate
```

**Mac/Linux**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

Get a Groq API key from:

https://console.groq.com

### 5. Create Sample Database

```bash
python setup_db.py
```

### 6. Launch Application

```bash
streamlit run app.py
```

---

## Example Questions

### Sales Analytics

```text
Top 10 customers by total spending
Revenue by country
Monthly revenue trend
```

### Product Analytics

```text
Top 5 products by quantity sold
Most popular product categories
Products that are out of stock
```

### Customer Analytics

```text
Premium customers by revenue
Average order value by country
```

---

## Future Improvements

* Conversational memory
* Multi-turn analytics workflows
* Advanced chart recommendations
* Dashboard pinning
* PostgreSQL support
* MySQL support
* Snowflake support
* Executive summary generation

---

## Why This Project?

Traditional BI tools require users to understand SQL and database schemas.

DataPilot AI lowers that barrier by allowing users to interact with data conversationally while still providing transparency through generated SQL, visualizations, and business insights.

The goal is to bridge the gap between business users and structured data.

---

## Author

**Tejasveer Singh**

GitHub: https://github.com/TejasveerSingh3010

---

## License

MIT License
