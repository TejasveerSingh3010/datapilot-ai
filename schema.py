"""
Reads database schema and formats it for the LLM.
"""

import sqlite3


def get_schema_description(db_path: str) -> str:
    """
    Returns a markdown-formatted string describing all tables and columns.
    """

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Get all tables
    cur.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        """
    )

    tables = [row[0] for row in cur.fetchall()]

    lines = ["# Database Schema\n"]

    for table in tables:

        lines.append(f"## Table: {table}")

        # ---- Column info ----
        cur.execute(f"PRAGMA table_info({table})")

        cols = cur.fetchall()

        lines.append("| Column | Type | Nullable | Primary Key |")
        lines.append("|--------|------|----------|-------------|")

        for col in cols:

            # col structure:
            # (cid, name, type, notnull, dflt_value, pk)

            nullable = "No" if col[3] else "Yes"
            pk = "Yes" if col[5] else "No"

            lines.append(
                f"| {col[1]} | {col[2]} | {nullable} | {pk} |"
            )

        # ---- Foreign keys ----
        cur.execute(f"PRAGMA foreign_key_list({table})")

        fks = cur.fetchall()

        if fks:

            lines.append("\n**Foreign Keys:**")

            for fk in fks:

                # fk structure:
                # (id, seq, table, from, to, ...)

                lines.append(
                    f"- `{fk[3]}` → `{fk[2]}.{fk[4]}`"
                )

        # ---- Sample rows ----
        cur.execute(f"SELECT * FROM {table} LIMIT 3")

        samples = cur.fetchall()

        if samples:

            col_names = [d[0] for d in cur.description]

            lines.append("\n**Sample rows:**")

            lines.append(
                "| " + " | ".join(col_names) + " |"
            )

            lines.append(
                "|" + "|".join(["---"] * len(col_names)) + "|"
            )

            for row in samples:

                lines.append(
                    "| " + " | ".join(str(v) for v in row) + " |"
                )

        lines.append("")

    conn.close()

    return "\n".join(lines)


if __name__ == "__main__":

    print(
        get_schema_description("data/ecommerce.db")
    )