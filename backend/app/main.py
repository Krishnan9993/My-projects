from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date
from .database import Base, engine, get_db
from . import models, schemas
from .security import verify_password, create_token, decode_token


Base.metadata.create_all(bind=engine)

app = FastAPI(title="CampusFlow ERP API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Please log in")
    payload = decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(401, "Session expired. Please log in again.")
    user = db.get(models.User, int(payload["sub"]))
    if not user or not user.active:
        raise HTTPException(401, "User not available")
    return user

def allow(*roles):
    def checker(user=Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(403, "You do not have permission for this action")
        return user
    return checker

@app.get("/")
def root():
    return {"name": "CampusFlow ERP API", "status": "running", "docs": "/docs"}

@app.post("/api/auth/login")
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return {"access_token": create_token(user.id, user.role), "token_type": "bearer",
            "user": {"id": user.id, "name": user.name, "email": user.email, "role": user.role}}

@app.get("/api/auth/me")
def me(user=Depends(current_user)):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db), user=Depends(current_user)):
    students = db.query(models.Student).count()
    faculty = db.query(models.Faculty).count()
    pending = db.query(func.coalesce(func.sum(models.Fee.amount), 0)).filter(models.Fee.status == "Pending").scalar()
    collected = db.query(func.coalesce(func.sum(models.Fee.amount), 0)).filter(models.Fee.status == "Paid").scalar()
    present = db.query(models.Attendance).filter(models.Attendance.date == date.today(), models.Attendance.status == "Present").count()
    return {"students": students, "faculty": faculty, "pending_fees": pending, "collected_fees": collected,
            "today_present": present, "notices": db.query(models.Notice).count(),
            "recent_notices": [{"id":n.id,"title":n.title,"body":n.body,"audience":n.audience,"created_at":n.created_at.isoformat()} for n in db.query(models.Notice).order_by(models.Notice.id.desc()).limit(5).all()]}

@app.get("/api/students")
def list_students(q: str = "", db: Session = Depends(get_db), user=Depends(current_user)):
    query = db.query(models.Student)
    if q:
        query = query.filter((models.Student.name.ilike(f"%{q}%")) | (models.Student.admission_no.ilike(f"%{q}%")) | (models.Student.department.ilike(f"%{q}%")))
    return query.order_by(models.Student.id.desc()).all()

@app.post("/api/students")
def create_student(data: schemas.StudentIn, db: Session = Depends(get_db), user=Depends(allow("admin"))):
    if db.query(models.Student).filter_by(admission_no=data.admission_no).first():
        raise HTTPException(409, "Admission number already exists")
    item = models.Student(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.put("/api/students/{item_id}")
def update_student(item_id: int, data: schemas.StudentIn, db: Session = Depends(get_db), user=Depends(allow("admin"))):
    item = db.get(models.Student, item_id)
    if not item: raise HTTPException(404, "Student not found")
    for k,v in data.model_dump().items(): setattr(item,k,v)
    db.commit(); db.refresh(item); return item

@app.delete("/api/students/{item_id}")
def delete_student(item_id: int, db: Session = Depends(get_db), user=Depends(allow("admin"))):
    item = db.get(models.Student, item_id)
    if not item: raise HTTPException(404, "Student not found")
    db.delete(item); db.commit(); return {"message":"Student deleted"}

@app.get("/api/faculty")
def list_faculty(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.Faculty).order_by(models.Faculty.name).all()

@app.post("/api/faculty")
def create_faculty(data: schemas.FacultyIn, db: Session = Depends(get_db), user=Depends(allow("admin"))):
    if db.query(models.Faculty).filter_by(employee_id=data.employee_id).first(): raise HTTPException(409,"Employee ID already exists")
    item=models.Faculty(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.get("/api/attendance")
def list_attendance(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.Attendance).order_by(models.Attendance.date.desc()).limit(200).all()

@app.post("/api/attendance")
def create_attendance(data: schemas.AttendanceIn, db: Session = Depends(get_db), user=Depends(allow("admin","faculty"))):
    student=db.get(models.Student,data.student_id)
    if not student: raise HTTPException(404,"Student not found")
    existing=db.query(models.Attendance).filter_by(student_id=data.student_id,subject=data.subject,date=data.date).first()
    if existing: raise HTTPException(409,"Attendance already marked for this student, subject and date")
    item=models.Attendance(student_id=student.id,student_name=student.name,**data.model_dump())
    db.add(item); db.commit(); db.refresh(item); return item

@app.get("/api/fees")
def list_fees(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.Fee).order_by(models.Fee.id.desc()).all()

@app.post("/api/fees")
def create_fee(data: schemas.FeeIn, db: Session = Depends(get_db), user=Depends(allow("admin","accountant"))):
    item=models.Fee(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.patch("/api/fees/{item_id}/pay")
def mark_paid(item_id: int, db: Session = Depends(get_db), user=Depends(allow("admin","accountant"))):
    item=db.get(models.Fee,item_id)
    if not item: raise HTTPException(404,"Fee record not found")
    item.status="Paid"; item.paid_on=date.today().isoformat(); db.commit(); db.refresh(item); return item

@app.get("/api/notices")
def list_notices(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.Notice).order_by(models.Notice.id.desc()).all()

@app.post("/api/notices")
def create_notice(data: schemas.NoticeIn, db: Session = Depends(get_db), user=Depends(allow("admin","faculty"))):
    item=models.Notice(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.get("/api/books")
def list_books(db: Session = Depends(get_db), user=Depends(current_user)):
    return db.query(models.Book).order_by(models.Book.title).all()

@app.post("/api/books")
def create_book(data: schemas.BookIn, db: Session = Depends(get_db), user=Depends(allow("admin","librarian"))):
    item=models.Book(**data.model_dump()); db.add(item); db.commit(); db.refresh(item); return item

@app.patch("/api/books/{item_id}/issue")
def issue_book(item_id: int, student_name: str, db: Session = Depends(get_db), user=Depends(allow("admin","librarian"))):
    item=db.get(models.Book,item_id)
    if not item: raise HTTPException(404,"Book not found")
    if not item.available: raise HTTPException(409,"Book is already issued")
    item.available=False; item.issued_to=student_name; db.commit(); db.refresh(item); return item

@app.patch("/api/books/{item_id}/return")
def return_book(item_id: int, db: Session = Depends(get_db), user=Depends(allow("admin","librarian"))):
    item=db.get(models.Book,item_id)
    if not item: raise HTTPException(404,"Book not found")
    item.available=True; item.issued_to=""; db.commit(); db.refresh(item); return item

@app.post("/api/ai/ask")
def ask_ai(question: dict, user=Depends(current_user)):
    q=str(question.get("question","")).lower()
    answers = [
        (["attendance"], "You can view attendance from the Attendance section. Contact your faculty if a record appears incorrect."),
        (["fee","fees","payment"], "Fee records and payment status are available in the Fees section. Demo payments are not real transactions."),
        (["exam","timetable","schedule"], "Check the Notices section for updates. Ask your department office for the officially approved examination schedule."),
        (["library","book"], "Library books and availability are listed in the Library section.")
    ]
    for keys, answer in answers:
        if any(k in q for k in keys): return {"answer": answer, "mode":"demo"}
    return {"answer":"I am Campus AI demo assistant. I can guide you about attendance, fees, exams, timetable and library. For official information, please contact your college office.", "mode":"demo"}
