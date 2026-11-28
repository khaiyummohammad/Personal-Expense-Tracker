
from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
import os

app = Flask(__name__)

DB_NAME = "expenses.db"

def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY,
            amount REAL DEFAULT 0
        )
    """)
    conn.execute("INSERT OR IGNORE INTO budget (id, amount) VALUES (1, 0)")
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = connect_db()
    expenses = conn.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
    budget = conn.execute("SELECT amount FROM budget WHERE id=1").fetchone()["amount"]
    total = conn.execute("SELECT SUM(amount) FROM expenses").fetchone()[0] or 0
    conn.close()
    return render_template("index.html", expenses=expenses, budget=budget, total=total)

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title")
    category = request.form.get("category")
    amount = request.form.get("amount")
    date = request.form.get("date")

    if title and category and amount and date:
        conn = connect_db()
        conn.execute(
            "INSERT INTO expenses (title, category, amount, date) VALUES (?, ?, ?, ?)",
            (title, category, float(amount), date)
        )
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/delete/<int:expense_id>")
def delete_expense(expense_id):
    conn = connect_db()
    conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/budget", methods=["POST"])
def set_budget():
    amount = request.form.get("budget")
    if amount:
        conn = connect_db()
        conn.execute("UPDATE budget SET amount=? WHERE id=1", (float(amount),))
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/api/expenses")
def api_expenses():
    conn = connect_db()
    data = conn.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in data])

init_db()

if __name__ == "__main__":
    app.run(debug=True)
