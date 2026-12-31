from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from db import init_db, get_connection
   # backend/main.py
   from fastapi import FastAPI

   app = FastAPI()

   @app.get("/")
   async def root():
       return {"message": "Expense Tracker API is alive!"}


# ── Pydantic models ──────────────────────────────────────────────

class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    amount: float = Field(..., gt=0)
    category: str = Field(..., pattern="^(Food|Travel|Bills|Shopping|Other)$")
    expense_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")


class ExpenseOut(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    expense_date: str
    created_at: str


class SummaryOut(BaseModel):
    total_spend: float
    total_count: int
    by_category: dict[str, float]


# ── Lifespan ─────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Personal Expense Tracker", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Endpoints ────────────────────────────────────────────────────

@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(category: Optional[str] = Query(None)):
    conn = get_connection()
    if category:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE category = ? ORDER BY expense_date DESC, id DESC",
            (category,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
        ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/expenses/summary", response_model=SummaryOut)
def get_summary():
    conn = get_connection()
    total_row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total, COUNT(*) AS cnt FROM expenses"
    ).fetchone()
    cat_rows = conn.execute(
        "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category"
    ).fetchall()
    conn.close()
    return {
        "total_spend": round(total_row["total"], 2),
        "total_count": total_row["cnt"],
        "by_category": {row["category"]: round(row["total"], 2) for row in cat_rows},
    }


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO expenses (title, amount, category, expense_date) VALUES (?, ?, ?, ?)",
        (payload.title, payload.amount, payload.category, payload.expense_date),
    )
    conn.commit()
    expense_id = cur.lastrowid
    row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    conn = get_connection()
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Expense not found")
    conn.close()
    return None
