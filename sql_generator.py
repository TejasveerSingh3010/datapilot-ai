import os
import re
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MAX_CORRECTION_ATTEMPTS = 3

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

SYSTEM_PROMPT = """
You are an expert SQL analyst.

Convert user questions into valid SQLite queries.

RULES:
1. Output ONLY SQL.
2. Use SELECT queries only.
3. Never use DELETE, DROP, UPDATE, INSERT.
4. Use proper joins.
5. Use aliases where needed.
6. Use LIMIT for top-N queries.
"""


def extract_sql(text):

    text = text.replace(
        "```sql",
        ""
    )

    text = text.replace(
        "```",
        ""
    )

    return text.strip()


def is_safe_query(sql):
    """Only a single read query may run. execute_sql also opens the file read-only."""

    return re.match(
        r"(SELECT|WITH)\b",
        sql.strip(),
        re.IGNORECASE
    ) is not None


def execute_sql(sql, db_path):

    conn = None

    try:

        # Read-only connection: SQLite itself refuses any write.
        uri = Path(db_path).resolve().as_uri() + "?mode=ro"

        conn = sqlite3.connect(uri, uri=True)

        cur = conn.cursor()

        cur.execute(sql)

        rows = cur.fetchall()

        columns = []

        if cur.description:

            columns = [
                d[0]
                for d in cur.description
            ]

        return True, {
            "columns": columns,
            "rows": rows
        }

    except Exception as e:

        return False, str(e)

    finally:

        if conn is not None:

            conn.close()


def generate_sql_with_correction(
    user_question,
    schema,
    db_path,
    verbose=False
):

    errors = []

    sql = ""

    for attempt in range(
        MAX_CORRECTION_ATTEMPTS
    ):

        if attempt == 0:

            prompt = f"""
Database Schema:

{schema}

User Question:
{user_question}
"""

        else:

            prompt = f"""
Previous SQL failed:

{sql}

Error:
{errors[-1]}

Fix the SQL.

Database Schema:

{schema}

User Question:
{user_question}
"""

        response = llm.invoke([
            ("system", SYSTEM_PROMPT),
            ("human", prompt)
        ])

        sql = extract_sql(
            response.content
        )

        if not is_safe_query(sql):

            return {
                "success": False,
                "sql": sql,
                "error": "Unsafe query blocked.",
                "result": None,
                "attempts": attempt + 1
            }

        ok, result = execute_sql(
            sql,
            db_path
        )

        if ok:

            return {
                "success": True,
                "sql": sql,
                "result": result,
                "error": None,
                "attempts": attempt + 1
            }

        else:

            errors.append(result)

    return {
        "success": False,
        "sql": sql,
        "error": errors[-1],
        "result": None,
        "attempts": MAX_CORRECTION_ATTEMPTS
    }


def generate_business_insight(
    question,
    sql,
    dataframe
):

    preview = dataframe.head(10).to_string()

    prompt = f"""
You are a senior business analyst.

A user asked:

{question}

Generated SQL:

{sql}

Query Result Preview:

{preview}

Generate:
1. Key business insight
2. Important trend or anomaly
3. Keep under 120 words
4. Be concise and professional
"""

    response = llm.invoke([
        (
            "system",
            "You are an expert business analyst."
        ),
        (
            "human",
            prompt
        )
    ])

    return response.content