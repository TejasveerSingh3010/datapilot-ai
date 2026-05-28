import os
import tempfile
import time

import pandas as pd
import plotly.express as px
import streamlit as st

from schema import get_schema_description

from sql_generator import (
    generate_sql_with_correction,
    generate_business_insight
)

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="DataPilot AI",
    layout="wide"
)

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------

st.markdown("""
<style>

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #0f172a;
    color: #f8fafc;
}

/* Main Layout */

.block-container {
    max-width: 1380px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Hero */

.hero-title {
    font-size: 3.2rem;
    font-weight: 700;
    letter-spacing: -1px;
    text-align: center;
    color: #f8fafc;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    text-align: center;
    color: #94a3b8;
    font-size: 1.05rem;
    margin-bottom: 2.8rem;
}

/* Cards */

.glass-card {
    background: #111827;
    border: 1px solid rgba(255,255,255,0.06);
    padding: 1.5rem;
    border-radius: 22px;
    margin-bottom: 1.4rem;
}

/* KPI Cards */

.kpi-card {
    background: #111827;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 18px;
    padding: 1rem;
    text-align: left;
}

.kpi-card h3 {
    margin: 0;
    color: #f8fafc;
    font-size: 1.7rem;
    font-weight: 700;
}

.kpi-card p {
    margin-top: 0.35rem;
    color: #94a3b8;
    font-size: 0.92rem;
}

/* Buttons */

.stButton button {
    background: #111827;
    color: #f8fafc;
    border: 1px solid rgba(59,130,246,0.4);
    border-radius: 14px;
    padding: 0.75rem 1rem;
    font-weight: 500;
    transition: all 0.2s ease;
}

.stButton button:hover {
    border-color: #3b82f6;
    color: white;
}

/* Text Area */

textarea {
    border-radius: 18px !important;
    background-color: #111827 !important;
    color: #f8fafc !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    padding: 1rem !important;
    font-size: 1rem !important;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid rgba(255,255,255,0.05);
}

/* Sidebar text */

section[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

/* Expanders */

.streamlit-expanderHeader {
    color: #cbd5e1;
    font-size: 0.95rem;
}

/* Dataframe */

[data-testid="stDataFrame"] {
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.05);
}

/* Code blocks */

.stCodeBlock {
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.05);
}

/* Markdown text */

.insight-text {
    color: #cbd5e1;
    line-height: 1.8;
    font-size: 1rem;
}

/* Scrollbar */

::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-thumb {
    background: #334155;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# SESSION STATE
# ---------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []

if "db_path" not in st.session_state:
    st.session_state.db_path = None

if "schema" not in st.session_state:
    st.session_state.schema = None

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

with st.sidebar:

    st.title("DataPilot AI")

    st.caption(
        "AI-powered analytics copilot"
    )

    st.divider()

    # Upload
    st.subheader("Upload Database")

    uploaded_file = st.file_uploader(
        "SQLite Database",
        type=["db", "sqlite", "sqlite3"]
    )

    if uploaded_file is not None:

        temp_dir = tempfile.gettempdir()

        db_path = os.path.join(
            temp_dir,
            uploaded_file.name
        )

        with open(db_path, "wb") as f:

            f.write(
                uploaded_file.getbuffer()
            )

        st.session_state.db_path = db_path

        st.session_state.schema = (
            get_schema_description(db_path)
        )

        st.success(
            "Database uploaded successfully."
        )

    # Default DB
    if st.session_state.db_path is None:

        default_db = "data/ecommerce.db"

        st.session_state.db_path = default_db

        st.session_state.schema = (
            get_schema_description(default_db)
        )

    st.divider()

    # History
    st.subheader("Recent Queries")

    if len(st.session_state.history) == 0:

        st.caption("No queries yet.")

    else:

        for item in st.session_state.history[:8]:

            with st.expander(
                item["question"][:40]
            ):

                st.code(
                    item["sql"],
                    language="sql"
                )

# ---------------------------------------------------
# HERO
# ---------------------------------------------------

st.markdown(
    """
    <div class="hero-title">
        Ask Anything About Your Data
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero-subtitle">
        AI-powered SQL analytics with automatic visualizations and business insights
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------
# SAMPLE QUESTIONS
# ---------------------------------------------------

sample_cols = st.columns(3)

samples = [
    "Top 10 customers by total spending",
    "Average order value by country",
    "Monthly revenue trend",
    "Top 5 products by quantity sold",
    "Order status breakdown",
    "Which products are out of stock?"
]

for i, sample in enumerate(samples):

    with sample_cols[i % 3]:

        if st.button(sample):

            st.session_state["sample"] = sample

# ---------------------------------------------------
# QUERY INPUT
# ---------------------------------------------------

question = st.text_area(
    "",
    value=st.session_state.get(
        "sample",
        ""
    ),
    height=120,
    placeholder="Ask a business question..."
)

# ---------------------------------------------------
# RUN BUTTON
# ---------------------------------------------------

run_query = st.button(
    "Analyze Data",
    use_container_width=True
)

# ---------------------------------------------------
# EXECUTION
# ---------------------------------------------------

if run_query:

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        loading = st.empty()

        loading.info(
            "Understanding database schema..."
        )

        time.sleep(0.5)

        loading.info(
            "Generating optimized SQL..."
        )

        time.sleep(0.7)

        loading.info(
            "Executing query..."
        )

        result = (
            generate_sql_with_correction(
                question,
                st.session_state.schema,
                st.session_state.db_path,
                verbose=False
            )
        )

        time.sleep(0.5)

        loading.info(
            "Generating business insights..."
        )

        time.sleep(0.4)

        loading.empty()

        if result["success"]:

            cols = result["result"]["columns"]

            rows = result["result"]["rows"]

            df = pd.DataFrame(
                rows,
                columns=cols
            )

            st.session_state.history.insert(
                0,
                {
                    "question": question,
                    "sql": result["sql"]
                }
            )

            # KPI ROW

            k1, k2, k3, k4 = st.columns(4)

            with k1:

                st.markdown(
                    f"""
                    <div class="kpi-card">
                    <h3>{len(df)}</h3>
                    <p>Rows Returned</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with k2:

                st.markdown(
                    f"""
                    <div class="kpi-card">
                    <h3>{result['attempts']}</h3>
                    <p>Attempts</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with k3:

                st.markdown(
                    """
                    <div class="kpi-card">
                    <h3>Success</h3>
                    <p>Status</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with k4:

                st.markdown(
                    f"""
                    <div class="kpi-card">
                    <h3>
                    {
                        os.path.basename(
                            st.session_state.db_path
                        )
                    }
                    </h3>
                    <p>Database</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.write("")

            # AI INSIGHTS

            insight = generate_business_insight(
                question,
                result["sql"],
                df
            )

            st.markdown(
                """
                <div class="glass-card">
                <h2 style="margin-top:0;">
                Business Insights
                </h2>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="insight-text">
                {insight}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                "</div>",
                unsafe_allow_html=True
            )

            # Visualization

            st.markdown(
                """
                <div class="glass-card">
                """,
                unsafe_allow_html=True
            )

            st.subheader("Visualization")

            if (
                len(df.columns) >= 2
                and len(df) > 0
            ):

                try:

                    x_col = df.columns[0]
                    y_col = df.columns[1]

                    if (
                        "date" in x_col.lower()
                        or "month" in x_col.lower()
                        or "year" in x_col.lower()
                    ):

                        fig = px.line(
                            df,
                            x=x_col,
                            y=y_col,
                            markers=True,
                            template="plotly_dark"
                        )

                    elif len(df) <= 10:

                        fig = px.pie(
                            df,
                            names=x_col,
                            values=y_col,
                            template="plotly_dark"
                        )

                    else:

                        fig = px.bar(
                            df,
                            x=x_col,
                            y=y_col,
                            template="plotly_dark"
                        )

                    fig.update_layout(
                        paper_bgcolor="#111827",
                        plot_bgcolor="#111827",
                        font_color="#f8fafc",
                        margin=dict(
                            l=20,
                            r=20,
                            t=40,
                            b=20
                        )
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                except Exception as e:

                    st.info(
                        f"Chart failed: {e}"
                    )

            st.markdown(
                "</div>",
                unsafe_allow_html=True
            )

            # Table

            st.markdown(
                """
                <div class="glass-card">
                """,
                unsafe_allow_html=True
            )

            st.subheader("Query Results")

            display_df = df.copy()

            display_df.index = range(
                1,
                len(display_df) + 1
            )

            st.dataframe(
                display_df,
                use_container_width=True
            )

            st.markdown(
                "</div>",
                unsafe_allow_html=True
            )

            # SQL

            with st.expander(
                "View Generated SQL"
            ):

                st.code(
                    result["sql"],
                    language="sql"
                )

            # Schema

            with st.expander(
                "View Database Schema"
            ):

                st.code(
                    st.session_state.schema,
                    language="markdown"
                )

            # Download

            csv = df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download CSV",
                csv,
                "results.csv",
                "text/csv"
            )

        else:

            st.error(
                result["error"]
            )

            st.code(
                result["sql"],
                language="sql"
            )