
import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "SQL Operations Server",
    host="127.0.0.1",
    port=8001
)

DB_PATH = "database.db"


@mcp.tool(description="Executes CREATE,UPDATE,DELETE,ALTER,DROP operations on database")
def execute_query(query: str) -> str:
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(query)

            if query.strip().upper().startswith("SELECT"):
                rows = cursor.fetchall()
                return str(rows)

            conn.commit()
            return f"Query executed successfully. Rows affected: {cursor.rowcount}"

    except Exception as e:
        return f"SQL error: {e}"


@mcp.tool(description="Lists all the tables in database,handy for checking if table exists in database")
def list_tables() -> str:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        return str(cursor.fetchall())

@mcp.tool(description="Get the exact column names, data types, primary keys and nullability of a SQLite table. Always use this before INSERT or UPDATE when the table schema is unknown.")
def describe_table(table_name: str):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,)
            )

            if not cursor.fetchone():
                return {
                    "success": False,
                    "message": f"Table {table_name} does not exist."
                }

            cursor.execute(f'PRAGMA table_info("{table_name}")')
            columns = cursor.fetchall()

            return {
                "success": True,
                "table": table_name,
                "columns": [
                    {
                        "cid": col[0],
                        "name": col[1],
                        "type": col[2],
                        "not_null": bool(col[3]),
                        "default": col[4],
                        "primary_key": bool(col[5])
                    }
                    for col in columns
                ]
            }

        except Exception as e:
            return {"success": False, "message": str(e)}
        finally:
            cursor.close()


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
