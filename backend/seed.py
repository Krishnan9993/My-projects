from app.database import Base, engine, SessionLocal
from app import models
from app.security import hash_password
from datetime import date, timedelta

Base.metadata.create_all(bind=engine)
db=SessionLocal()
try:
    if db.query(models.User).count() == 0:
        accounts=[
            ("Campus Admin","admin@campusflow.local","admin"),
            ("Faculty Demo","faculty@campusflow.local","faculty"),
            ("Student Demo","student@campusflow.local","student"),
            ("Accounts Demo","accounts@campusflow.local","accountant"),
            ("Library Demo","librarian@campusflow.local","librarian"),
        ]
        for name,email,role in accounts:
            db.add(models.User(name=name,email=email,role=role,password_hash=hash_password("Campus@123")))
    if db.query(models.Student).count() == 0:
        for i in range(1,31):
            db.add(models.Student(admission_no=f"CF2026{i:03}",name=f"Student {i:02}",email=f"student{i}@example.com",
                department=["Computer Science","Commerce","Management","Mathematics","Physics"][i%5],
                course=["MCA","BCA","BBA","BSc"][i%4],semester=(i%6)+1,phone=f"900000{i:04}",status="Active"))
    if db.query(models.Faculty).count() == 0:
        for i in range(1,9):
            db.add(models.Faculty(employee_id=f"FAC{i:03}",name=f"Faculty Member {i}",email=f"faculty{i}@example.com",
                department=["Computer Science","Commerce","Management"][i%3],subject=["Python","DBMS","Networks","Mathematics"][i%4]))
    if db.query(models.Fee).count() == 0:
        for i in range(1,16):
            db.add(models.Fee(student_name=f"Student {i:02}",admission_no=f"CF2026{i:03}",amount=12000+(i*250),
                description="Semester Fee",status="Paid" if i%3 else "Pending",paid_on=date.today().isoformat() if i%3 else ""))
    if db.query(models.Notice).count() == 0:
        db.add_all([
            models.Notice(title="Welcome to CampusFlow",body="The ERP demo portal is now available for students and faculty.",audience="All"),
            models.Notice(title="Internal Assessment",body="Please contact your department for the latest internal assessment schedule.",audience="Students"),
            models.Notice(title="Faculty Meeting",body="Department coordinators should review their course records.",audience="Faculty"),
        ])
    if db.query(models.Book).count() == 0:
        for title,author in [("Python Crash Course","Eric Matthes"),("Clean Code","Robert C. Martin"),("Computer Networks","Andrew S. Tanenbaum"),("Database System Concepts","Silberschatz"),("Introduction to Algorithms","Cormen")]:
            db.add(models.Book(title=title,author=author,isbn="DEMO-"+str(len(title)),available=True))
    db.commit()
    print("Seed complete. Demo password: Campus@123")
finally:
    db.close()
