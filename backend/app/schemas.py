from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import date

class LoginIn(BaseModel):
    email: str
    password: str

class StudentIn(BaseModel):
    admission_no: str
    name: str
    email: str = ""
    department: str = "Computer Science"
    course: str = "MCA"
    semester: int = 1
    phone: str = ""
    status: str = "Active"

class FacultyIn(BaseModel):
    employee_id: str
    name: str
    email: str = ""
    department: str = "Computer Science"
    subject: str = ""

class AttendanceIn(BaseModel):
    student_id: int
    subject: str
    date: date
    status: str = "Present"

class FeeIn(BaseModel):
    student_name: str
    admission_no: str
    amount: float
    description: str = "Semester Fee"
    status: str = "Pending"

class NoticeIn(BaseModel):
    title: str
    body: str
    audience: str = "All"

class BookIn(BaseModel):
    title: str
    author: str = ""
    isbn: str = ""
