"""
DataSite Academy - FastAPI Backend
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Any
import json
import uuid
from datetime import datetime
from contextlib import asynccontextmanager

from database import get_db, init_db, seed_db

app = FastAPI(title="DataSite Academy API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pydantic Models ---
class UserCreate(BaseModel):
    full_name: str
    email: str
    password_hash: str
    role: str = "student"
    phone: Optional[str] = None
    parent_phone: Optional[str] = None
    address: Optional[str] = None
    subject: Optional[str] = None
    stage: Optional[str] = None
    is_active: bool = True
    joined_date: Optional[str] = None

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    password_hash: Optional[str] = None
    role: Optional[str] = None
    phone: Optional[str] = None
    parent_phone: Optional[str] = None
    address: Optional[str] = None
    subject: Optional[str] = None
    stage: Optional[str] = None
    is_active: Optional[bool] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class GroupCreate(BaseModel):
    name: str
    subject: str
    stage: Optional[str] = None
    teacher_id: Optional[str] = None
    teacher_name: Optional[str] = None
    room: Optional[str] = None
    days: Optional[Any] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    max_students: int = 15
    current_students: int = 0
    is_active: bool = True

class GroupUpdate(BaseModel):
    name: Optional[str] = None
    subject: Optional[str] = None
    stage: Optional[str] = None
    teacher_id: Optional[str] = None
    teacher_name: Optional[str] = None
    room: Optional[str] = None
    days: Optional[Any] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    max_students: Optional[int] = None
    current_students: Optional[int] = None
    is_active: Optional[bool] = None

class EnrollmentCreate(BaseModel):
    student_id: str
    group_id: str
    enrolled_date: Optional[str] = None
    is_active: bool = True

class ScoreCreate(BaseModel):
    student_id: str
    student_name: Optional[str] = None
    group_id: Optional[str] = None
    group_name: Optional[str] = None
    teacher_id: Optional[str] = None
    subject: Optional[str] = None
    score: int
    comment: Optional[str] = None
    date: Optional[str] = None
    lesson_topic: Optional[str] = None

class PaymentCreate(BaseModel):
    student_id: str
    student_name: Optional[str] = None
    teacher_id: Optional[str] = None
    teacher_name: Optional[str] = None
    subject: Optional[str] = None
    month: Optional[str] = None
    year: Optional[int] = None
    amount: Optional[int] = None
    status: str = "pending"
    paid_date: Optional[str] = None
    note: Optional[str] = None

class PaymentUpdate(BaseModel):
    status: Optional[str] = None
    paid_date: Optional[str] = None
    amount: Optional[int] = None
    note: Optional[str] = None

class TeacherPaymentCreate(BaseModel):
    teacher_id: str
    teacher_name: Optional[str] = None
    subject: Optional[str] = None
    type: str = "salary"
    month: Optional[str] = None
    year: Optional[int] = None
    amount: Optional[int] = None
    paid_date: Optional[str] = None
    note: Optional[str] = None

class ChallengeQuestionCreate(BaseModel):
    subject: Optional[str] = None
    stage: Optional[str] = None
    question: str
    options: Optional[Any] = None
    correct_answer: Optional[int] = None
    points: int = 2
    created_by: Optional[str] = None
    week_number: Optional[int] = None
    year: Optional[int] = None
    is_active: bool = True

class ChallengeResultCreate(BaseModel):
    student_id: str
    student_name: Optional[str] = None
    subject: Optional[str] = None
    stage: Optional[str] = None
    week_number: Optional[int] = None
    year: Optional[int] = None
    total_points: Optional[int] = None
    added_to_score: bool = False
    date: Optional[str] = None

class WorkPlanCreate(BaseModel):
    subject: Optional[str] = None
    teacher_name: Optional[str] = None
    title: str
    description: Optional[str] = None
    weeks: Optional[Any] = None
    is_active: bool = True
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class WorkPlanUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    weeks: Optional[Any] = None
    updated_at: Optional[str] = None


# --- Helper ---
def gen_id():
    return str(uuid.uuid4())[:12]


def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    # Parse JSON fields
    for key in ['days', 'options', 'weeks']:
        if key in d and d[key] and isinstance(d[key], str):
            try:
                d[key] = json.loads(d[key])
            except (json.JSONDecodeError, TypeError):
                pass
    # Convert is_active to boolean
    if 'is_active' in d:
        d['is_active'] = bool(d['is_active'])
    if 'added_to_score' in d:
        d['added_to_score'] = bool(d['added_to_score'])
    return d


# --- Auth Endpoints ---
@app.post("/api/auth/login")
async def login(req: LoginRequest):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE LOWER(email)=LOWER(?)", (req.email,))
    user = c.fetchone()
    conn.close()
    if not user:
        raise HTTPException(status_code=401, detail="Email yoki parol noto'g'ri")
    user_dict = row_to_dict(user)
    if user_dict['password_hash'] != req.password:
        raise HTTPException(status_code=401, detail="Email yoki parol noto'g'ri")
    if not user_dict['is_active']:
        raise HTTPException(status_code=403, detail="Akkauntingiz faol emas")
    return {"user": user_dict}


@app.post("/api/auth/register")
async def register(req: UserCreate):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE LOWER(email)=LOWER(?)", (req.email,))
    if c.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Bu email allaqachon ro'yxatdan o'tgan")
    uid = gen_id()
    c.execute("""INSERT INTO users (id, full_name, email, password_hash, role, phone,
                 parent_phone, address, subject, stage, is_active, joined_date)
                 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
              (uid, req.full_name, req.email, req.password_hash, req.role,
               req.phone, req.parent_phone, req.address, req.subject, req.stage,
               1 if req.is_active else 0, req.joined_date or datetime.now().isoformat()))
    conn.commit()
    c.execute("SELECT * FROM users WHERE id=?", (uid,))
    user = row_to_dict(c.fetchone())
    conn.close()
    return {"user": user}


# --- Generic CRUD for all tables ---
TABLE_MAP = {
    "users": "users",
    "groups": "groups_",
    "enrollments": "enrollments",
    "scores": "scores",
    "payments": "payments",
    "teacher_payments": "teacher_payments",
    "challenge_questions": "challenge_questions",
    "challenge_results": "challenge_results",
    "work_plans": "work_plans",
}


@app.get("/api/tables/{table}")
async def get_all(table: str, search: str = "", limit: int = 200):
    real_table = TABLE_MAP.get(table)
    if not real_table:
        raise HTTPException(status_code=404, detail=f"Table '{table}' not found")
    conn = get_db()
    c = conn.cursor()
    if search:
        # Search across all text columns
        c.execute(f"SELECT * FROM {real_table}")
        all_rows = c.fetchall()
        conn.close()
        results = []
        for row in all_rows:
            d = row_to_dict(row)
            match = False
            for v in d.values():
                if isinstance(v, str) and search.lower() in v.lower():
                    match = True
                    break
            if match:
                results.append(d)
        return {"data": results[:limit]}
    else:
        c.execute(f"SELECT * FROM {real_table} LIMIT ?", (limit,))
        rows = c.fetchall()
        conn.close()
        return {"data": [row_to_dict(r) for r in rows]}


@app.get("/api/tables/{table}/{item_id}")
async def get_one(table: str, item_id: str):
    real_table = TABLE_MAP.get(table)
    if not real_table:
        raise HTTPException(status_code=404, detail=f"Table '{table}' not found")
    conn = get_db()
    c = conn.cursor()
    c.execute(f"SELECT * FROM {real_table} WHERE id=?", (item_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return row_to_dict(row)


@app.post("/api/tables/{table}")
async def create_item(table: str, data: dict):
    real_table = TABLE_MAP.get(table)
    if not real_table:
        raise HTTPException(status_code=404, detail=f"Table '{table}' not found")

    if 'id' not in data or not data['id']:
        data['id'] = gen_id()

    # Serialize JSON fields
    for key in ['days', 'options', 'weeks']:
        if key in data and not isinstance(data[key], str):
            data[key] = json.dumps(data[key])

    # Convert bool to int
    for key in ['is_active', 'added_to_score']:
        if key in data:
            data[key] = 1 if data[key] else 0

    conn = get_db()
    c = conn.cursor()
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    try:
        c.execute(f"INSERT INTO {real_table} ({cols}) VALUES ({placeholders})", list(data.values()))
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

    c.execute(f"SELECT * FROM {real_table} WHERE id=?", (data['id'],))
    row = c.fetchone()
    conn.close()
    return row_to_dict(row)


@app.put("/api/tables/{table}/{item_id}")
@app.patch("/api/tables/{table}/{item_id}")
async def update_item(table: str, item_id: str, data: dict):
    real_table = TABLE_MAP.get(table)
    if not real_table:
        raise HTTPException(status_code=404, detail=f"Table '{table}' not found")

    # Serialize JSON fields
    for key in ['days', 'options', 'weeks']:
        if key in data and not isinstance(data[key], str):
            data[key] = json.dumps(data[key])

    for key in ['is_active', 'added_to_score']:
        if key in data:
            data[key] = 1 if data[key] else 0

    # Remove id from update data
    data.pop('id', None)
    if not data:
        raise HTTPException(status_code=400, detail="No data to update")

    conn = get_db()
    c = conn.cursor()
    set_clause = ", ".join([f"{k}=?" for k in data.keys()])
    try:
        c.execute(f"UPDATE {real_table} SET {set_clause} WHERE id=?", list(data.values()) + [item_id])
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

    c.execute(f"SELECT * FROM {real_table} WHERE id=?", (item_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return row_to_dict(row)


@app.delete("/api/tables/{table}/{item_id}")
async def delete_item(table: str, item_id: str):
    real_table = TABLE_MAP.get(table)
    if not real_table:
        raise HTTPException(status_code=404, detail=f"Table '{table}' not found")
    conn = get_db()
    c = conn.cursor()
    c.execute(f"DELETE FROM {real_table} WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}


# --- Startup ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    seed_db()
    yield

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
