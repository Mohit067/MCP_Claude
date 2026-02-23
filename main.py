from fastmcp import FastMCP
import os
import sqlite3
import re

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")

mcp = FastMCP("ExpenseTracker")
import sqlite3

DB_PATH = r"C:\Users\MM0956\Documents\Expense-tracker-MCP\expenses.db"

# ---------------------- Init DB ----------------------
def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)
init_db()

# curson is a intermideate object that allows us to execute SQL commands and fetch results. The cursor is used to execute SQL commands and retrieve data from the database.
# ---------------------- Tools ----------------------

@mcp.tool()
def add_expense(date, amount, category, subcategory="", note=""):
    """Add a new expense entry"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
    return {"status": "ok", "id": cur.lastrowid}


@mcp.tool()
def get_expense_by_id(expense_id: int):
    """Get expense details by ID"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT * FROM expenses WHERE id=?", (expense_id,))
        row = cur.fetchone()
    return dict(zip([column[0] for column in cur.description], row)) if row else None


@mcp.tool()
def list_expenses(limit: int = 10, offset: int = 0):
    """List expenses with pagination"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT * FROM expenses ORDER BY date DESC LIMIT ? OFFSET ?", (limit, offset))
        rows = cur.fetchall()
    columns = [col[0] for col in cur.description]
    return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
def update_expense(expense_id: int, date=None, amount=None, category=None, subcategory=None, note=None):
    """Update an expense by ID"""
    updates = []
    params = []
    for key, value in {"date": date, "amount": amount, "category": category, "subcategory": subcategory, "note": note}.items():
        if value is not None:
            updates.append(f"{key}=?")
            params.append(value)
    if not updates:
        return {"status": "no_update"}
    params.append(expense_id)
    with sqlite3.connect(DB_PATH) as c:
        c.execute(f"UPDATE expenses SET {', '.join(updates)} WHERE id=?", params)
    return {"status": "ok"}


@mcp.tool()
def delete_expense(expense_id: int):
    """Delete an expense by ID"""
    with sqlite3.connect(DB_PATH) as c:
        c.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    return {"status": "ok"}


@mcp.tool()
def sum_expenses(start_date=None, end_date=None, category=None):
    """Get total expenses optionally filtered by date range or category"""
    query = "SELECT SUM(amount) FROM expenses WHERE 1=1"
    params = []
    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)
    if category:
        query += " AND category = ?"
        params.append(category)
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(query, params)
        total = cur.fetchone()[0] or 0
    return {"total": total}


@mcp.tool()
def list_categories():
    """List all unique categories"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT DISTINCT category FROM expenses")
        rows = cur.fetchall()
    return [r[0] for r in rows]


@mcp.tool()
def expenses_by_category(category: str):
    """Get all expenses in a category"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT * FROM expenses WHERE category=?", (category,))
        rows = cur.fetchall()
    columns = [col[0] for col in cur.description]
    return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
def expenses_in_date_range(start_date, end_date):
    """Get all expenses between two dates"""
    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute("SELECT * FROM expenses WHERE date BETWEEN ? AND ? ORDER BY date", (start_date, end_date))
        rows = cur.fetchall()
    columns = [col[0] for col in cur.description]
    return [dict(zip(columns, row)) for row in rows]


@mcp.tool()
def query_expenses(user_query: str):
    """
    Execute a dynamic query on the expenses database based on user input.

    The tool will try to interpret user_query and fetch relevant results.
    Examples of user_query:
    - "Get all expenses in March 2026"
    - "Show expenses where amount > 1000"
    - "Total spent on Food category"
    """

    with sqlite3.connect(DB_PATH) as c:
        # Preprocess simple queries for common cases
        query = "SELECT * FROM expenses"
        params = []

        # Date range extraction (format YYYY-MM-DD)
        date_matches = re.findall(r"\d{4}-\d{2}-\d{2}", user_query)
        if len(date_matches) == 2:
            query += " WHERE date BETWEEN ? AND ?"
            params.extend(date_matches)
        elif len(date_matches) == 1:
            query += " WHERE date = ?"
            params.append(date_matches[0])

        # Amount filter
        amount_match = re.search(r"amount\s*(>|<|=)\s*(\d+\.?\d*)", user_query)
        if amount_match:
            op, amt = amount_match.groups()
            if "WHERE" in query:
                query += f" AND amount {op} ?"
            else:
                query += f" WHERE amount {op} ?"
            params.append(float(amt))

        # Category filter
        category_match = re.search(r"category\s*=\s*'(\w+)'", user_query, re.IGNORECASE)
        if category_match:
            cat = category_match.group(1)
            if "WHERE" in query:
                query += " AND category = ?"
            else:
                query += " WHERE category = ?"
            params.append(cat)

        # Special case: SUM
        if "total" in user_query.lower() or "sum" in user_query.lower():
            query = query.replace("*", "SUM(amount) as total")

        # Execute query
        cur = c.execute(query, params)
        rows = cur.fetchall()
        columns = [col[0] for col in cur.description]

    # Return results
    if "SUM" in query:
        return {"total": rows[0][0] or 0}
    return [dict(zip(columns, row)) for row in rows]



@mcp.tool()
def add_multiple_expenses(user_request: str, count: int = 5):
    """
    Generate and add multiple expense entries to the database based on user_request.

    Example user_request:
    - "Add 5 random expenses"
    - "Add 3 Food and Travel expenses"
    """
    import random
    from datetime import datetime, timedelta

    # Example categories and subcategories
    categories = ["Food", "Travel", "Shopping", "Entertainment", "Bills", "Health"]
    subcategories = {
        "Food": ["Groceries", "Restaurant", "Snacks"],
        "Travel": ["Taxi", "Flight", "Bus"],
        "Shopping": ["Clothes", "Gadgets", "Books"],
        "Entertainment": ["Movies", "Concert", "Games"],
        "Bills": ["Electricity", "Water", "Internet"],
        "Health": ["Medicine", "Doctor", "Gym"]
    }

    added_expenses = []

    for _ in range(count):
        # Random date in last 30 days
        date = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
        
        # Choose category based on user_request or random
        category = next((cat for cat in categories if cat.lower() in user_request.lower()), random.choice(categories))
        subcategory = random.choice(subcategories.get(category, [""]))
        
        # Random amount between 50 and 2000
        amount = round(random.uniform(50, 2000), 2)
        
        # Random note
        note = f"Auto-generated {category} expense"
        
        # Add to database
        result = add_expense(date=date, amount=amount, category=category, subcategory=subcategory, note=note)
        added_expenses.append({
            "id": result["id"],
            "date": date,
            "category": category,
            "subcategory": subcategory,
            "amount": amount,
            "note": note
        })

    return {"status": "ok", "added_expenses": added_expenses}


# for locally the main function is not needed, but for MCP remote we need to run the server

def main():
    # Initialize and run the server
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
