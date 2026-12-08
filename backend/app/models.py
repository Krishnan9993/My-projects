from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, date
from .database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    role: Mapped[str] = mapped_column(String(30), default="student")
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    admission_no: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), default="")
    department: Mapped[str] = mapped_column(String(100), default="Computer Science")
    course: Mapped[str] = mapped_column(String(100), default="MCA")
    semester: Mapped[int] = mapped_column(Integer, default=1)
    phone: Mapped[str] = mapped_column(String(30), default="")
    status: Mapped[str] = mapped_column(String(30), default="Active")

class Faculty(Base):
    __tablename__ = "faculty"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    employee_id: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), default="")
    department: Mapped[str] = mapped_column(String(100), default="Computer Science")
    subject: Mapped[str] = mapped_column(String(100), default="")

class Attendance(Base):
    __tablename__ = "attendance"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    student_name: Mapped[str] = mapped_column(String(120))
    subject: Mapped[str] = mapped_column(String(100))
    date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="Present")

class Fee(Base):
    __tablename__ = "fees"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_name: Mapped[str] = mapped_column(String(120))
    admission_no: Mapped[str] = mapped_column(String(40))
    amount: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(String(120), default="Semester Fee")
    status: Mapped[str] = mapped_column(String(20), default="Pending")
    paid_on: Mapped[str] = mapped_column(String(30), default="")

class Notice(Base):
    __tablename__ = "notices"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(180))
    body: Mapped[str] = mapped_column(Text)
    audience: Mapped[str] = mapped_column(String(30), default="All")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(180))
    author: Mapped[str] = mapped_column(String(120), default="")
    isbn: Mapped[str] = mapped_column(String(40), default="")
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    issued_to: Mapped[str] = mapped_column(String(120), default="")
